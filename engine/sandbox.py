#!/usr/bin/env python3
"""Session execution sandbox (Fork A: container-per-tenant).

A tenant's session runs ``claude -p`` which executes bash, writes files, and runs
git in the tenant's workspace — arbitrary code execution. On shared self-serve
infra that MUST be confined so a tenant's session can never touch the host or
another tenant's volume. This module is the seam: the engine's one spawn site
hands a runner the ``(argv, cwd, env)`` it would have Popen'd, and the runner
returns the argv + Popen kwargs to actually launch.

- ``LocalRunner`` — today's behaviour, byte-identical: run on the host. The
  single-tenant default; nothing changes unless a tenant opts into a sandbox.
- ``ContainerRunner`` — wrap the command in ``docker run`` with the tenant's
  volume mounted, only whitelisted env injected (BYOK key), a non-root user,
  read-only root FS, dropped caps, and memory/cpu/pid limits.

Fork A is container-*per-tenant* (one long-lived container + volume); production
will ``docker exec`` into that container. ``docker run --rm`` here is the same
isolation contract with an ephemeral container — the security flags are what
matter, and they are identical either way.
"""
import os
from dataclasses import dataclass, field
from typing import Optional

# Env vars allowed to cross into the sandbox from the host child-env. Everything
# else (the operator's shell, other tenants' anything) is left at the boundary.
DEFAULT_ENV_WHITELIST = ("ANTHROPIC_API_KEY",)

DEFAULT_WORKDIR = "/workspace"
DEFAULT_MEMORY = "2g"
DEFAULT_CPUS = "2"
DEFAULT_PIDS_LIMIT = 512
DEFAULT_USER = "10001:10001"     # non-root; never run a tenant session as root
DEFAULT_NETWORK = "bridge"       # sessions need the API; use "none" to lock down


@dataclass
class SandboxSpec:
    """Everything the container runner needs to confine one tenant's session."""
    image: str
    volume: str                       # docker named volume OR host path -> workdir
    tenant_id: str = "default"
    workdir: str = DEFAULT_WORKDIR
    memory: str = DEFAULT_MEMORY
    cpus: str = DEFAULT_CPUS
    pids_limit: int = DEFAULT_PIDS_LIMIT
    user: str = DEFAULT_USER
    network: str = DEFAULT_NETWORK
    env_whitelist: tuple = DEFAULT_ENV_WHITELIST
    entrypoint: Optional[str] = None  # override image entrypoint when needed
    extra_run_args: list = field(default_factory=list)


class LocalRunner:
    """Run the session directly on the host — the single-tenant default."""

    def wrap(self, argv: list, cwd: str, env: dict):
        return list(argv), {"cwd": cwd, "env": env}


class ContainerRunner:
    """Run the session inside the tenant's container (Fork A)."""

    def __init__(self, spec: SandboxSpec):
        self.spec = spec

    def _forward_env(self, env: dict) -> dict:
        """Only whitelisted host vars cross in, plus tenant vars the engine needs
        INSIDE the sandbox (pointing at the mounted volume, not any host path)."""
        s = self.spec
        forwarded = {k: env[k] for k in s.env_whitelist if k in env and env[k] is not None}
        forwarded["AUTOAGENT_TENANT_ID"] = s.tenant_id
        forwarded["AUTOAGENT_HOME"] = f"{s.workdir}/.autoagent"
        return forwarded

    def build_docker_argv(self, argv: list, env: dict) -> list:
        s = self.spec
        docker = [
            "docker", "run", "--rm", "-i",
            "--network", s.network,
            "--memory", s.memory,
            "--cpus", s.cpus,
            "--pids-limit", str(s.pids_limit),
            "--user", s.user,
            "--read-only",                      # root FS immutable; writes go to the volume
            "--tmpfs", "/tmp",
            "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges",
            "-v", f"{s.volume}:{s.workdir}",
            "-w", s.workdir,
        ]
        for k, v in self._forward_env(env).items():
            docker += ["-e", f"{k}={v}"]
        if s.entrypoint is not None:
            docker += ["--entrypoint", s.entrypoint]
        docker += list(s.extra_run_args)
        docker.append(s.image)
        docker += list(argv)
        return docker

    def wrap(self, argv: list, cwd: str, env: dict):
        # cwd is irrelevant on the host (the container's -w sets the working dir).
        # env=None => the docker CLI inherits the host env to reach the daemon;
        # the *container* env is ONLY what -e forwards, so host secrets never leak.
        return self.build_docker_argv(argv, env), {"cwd": None, "env": None}


def get_runner(ctx):
    """Select the runner for a project/tenant from its config.

    ``config["sandbox"] == "container"`` opts into Fork A; anything else (the
    default) stays on the host. Kept deliberately explicit so a misconfig fails
    to a *more* isolated state is impossible — you never get a container by
    accident, and you never lose the host default silently.
    """
    cfg = getattr(ctx, "config", {}) or {}
    if cfg.get("sandbox") != "container":
        return LocalRunner()
    image = cfg.get("sandbox_image") or os.environ.get("AUTOAGENT_SANDBOX_IMAGE")
    if not image:
        raise RuntimeError(
            "sandbox=container requires 'sandbox_image' in config or "
            "AUTOAGENT_SANDBOX_IMAGE — refusing to launch an unconfigured sandbox."
        )
    from tenant import current_tenant
    t = current_tenant()
    volume = cfg.get("sandbox_volume") or str(t.data_root)
    spec = SandboxSpec(
        image=image,
        volume=volume,
        tenant_id=t.tenant_id,
        memory=str(cfg.get("sandbox_memory", DEFAULT_MEMORY)),
        cpus=str(cfg.get("sandbox_cpus", DEFAULT_CPUS)),
        pids_limit=int(cfg.get("sandbox_pids_limit", DEFAULT_PIDS_LIMIT)),
        network=cfg.get("sandbox_network", DEFAULT_NETWORK),
    )
    return ContainerRunner(spec)
