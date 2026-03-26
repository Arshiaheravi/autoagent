#!/usr/bin/env python3
"""Tests for registry.py — ProjectContext, register, get, list, remove, migrate."""
import json
import os
import shutil
import tempfile
import pytest
from pathlib import Path

# Override AGENCY_HOME before importing registry
_test_home = tempfile.mkdtemp(prefix="autoagent_test_")
os.environ["AUTOAGENT_HOME"] = _test_home

import registry
registry.AGENCY_HOME = Path(_test_home)


@pytest.fixture(autouse=True)
def clean_agency():
    """Reset agency state between tests."""
    # Ensure we're using our test home
    registry.AGENCY_HOME = Path(_test_home)
    agency_file = Path(_test_home) / "agency.json"
    if agency_file.exists():
        agency_file.unlink()
    projects_dir = Path(_test_home) / "projects"
    if projects_dir.exists():
        shutil.rmtree(projects_dir)
    projects_dir.mkdir(exist_ok=True)
    # Create skills dir so migration can check it
    skills_dir = Path(_test_home) / "skills"
    skills_dir.mkdir(exist_ok=True)
    yield


@pytest.fixture
def fake_project(tmp_path):
    """Create a minimal fake project directory."""
    proj = tmp_path / "myproject"
    proj.mkdir()
    (proj / "src").mkdir()
    (proj / "tests").mkdir()
    (proj / ".gitignore").write_text("*.pyc\n")
    return proj


@pytest.fixture
def fake_v1(tmp_path):
    """Create a minimal V1 autoagent directory inside a fake project."""
    proj = tmp_path / "myproject"
    proj.mkdir()
    v1 = proj / "autoagent"
    v1.mkdir()
    (v1 / "run.py").write_text("# V1 run.py stub")
    (v1 / "PROJECT.md").write_text("# My Project")
    (v1 / "NORTH_STAR.md").write_text("# North Star")
    (v1 / "sessions.json").write_text('[{"session": 1}]')
    mem = v1 / "memory"
    mem.mkdir()
    (mem / "backlog.md").write_text("- [ ] task 1")
    (mem / "activity_log.md").write_text("## session 1")
    skills = v1 / "skills"
    skills.mkdir()
    (skills / "coding.md").write_text("# Coding")  # universal — should NOT be copied
    (skills / "my-domain.md").write_text("# Domain")  # domain — SHOULD be copied
    # Put a universal skill in shared location so migration can detect overlap
    (Path(_test_home) / "skills" / "coding.md").write_text("# Shared coding")
    return proj, v1


# ── ProjectContext tests ──

def test_project_context_paths():
    ctx = registry.ProjectContext(
        name="test",
        project_root=Path("/tmp/test"),
        agency_home=Path(_test_home),
    )
    assert ctx.project_home == Path(_test_home) / "projects" / "test"
    assert ctx.memory_dir == ctx.project_home / "memory"
    assert ctx.agents_dir == ctx.project_home / "agents"
    assert ctx.sessions_file == ctx.project_home / "sessions.json"
    assert ctx.prompt_file == Path(_test_home) / "templates" / "PROMPT.md"
    assert ctx.meta_dir == Path(_test_home) / "templates" / "meta"


def test_project_context_skills_dirs():
    ctx = registry.ProjectContext(
        name="test",
        project_root=Path("/tmp/test"),
        agency_home=Path(_test_home),
    )
    dirs = ctx.skills_dirs()
    assert dirs[0] == Path(_test_home) / "skills"


def test_project_context_ensure_dirs(fake_project):
    ctx = registry.ProjectContext(
        name="test",
        project_root=fake_project,
        agency_home=Path(_test_home),
    )
    ctx.ensure_dirs()
    assert ctx.project_home.exists()
    assert ctx.memory_dir.exists()
    assert ctx.agents_dir.exists()
    assert (ctx.project_home / "skills").exists()


def test_project_context_symlink(fake_project):
    ctx = registry.ProjectContext(
        name="test",
        project_root=fake_project,
        agency_home=Path(_test_home),
    )
    ctx.ensure_dirs()
    ctx.ensure_symlink()
    link = fake_project / ".autoagent"
    assert link.is_symlink()
    assert link.resolve() == ctx.project_home.resolve()
    # .gitignore should have .autoagent
    assert ".autoagent" in (fake_project / ".gitignore").read_text()


def test_project_context_symlink_idempotent(fake_project):
    ctx = registry.ProjectContext(
        name="test",
        project_root=fake_project,
        agency_home=Path(_test_home),
    )
    ctx.ensure_dirs()
    ctx.ensure_symlink()
    ctx.ensure_symlink()  # should not raise
    assert (fake_project / ".autoagent").is_symlink()


# ── Register / Get / List / Remove ──

def test_register_creates_project(fake_project):
    ctx = registry.register("myproj", fake_project)
    assert ctx.name == "myproj"
    assert ctx.project_root == fake_project
    assert ctx.project_home.exists()
    assert ctx.memory_dir.exists()


def test_register_nonexistent_path_raises():
    with pytest.raises(FileNotFoundError):
        registry.register("bad", "/nonexistent/path")


def test_get_returns_project_context(fake_project):
    registry.register("myproj", fake_project)
    ctx = registry.get("myproj")
    assert ctx.name == "myproj"
    assert ctx.project_root == fake_project


def test_get_nonexistent_raises():
    with pytest.raises(KeyError):
        registry.get("nope")


def test_list_projects_empty():
    assert registry.list_projects() == []


def test_list_projects_returns_registered(fake_project):
    registry.register("myproj", fake_project)
    projects = registry.list_projects()
    assert len(projects) == 1
    assert projects[0]["name"] == "myproj"
    assert projects[0]["path"] == str(fake_project)


def test_remove_unregisters(fake_project):
    registry.register("myproj", fake_project)
    registry.remove("myproj")
    assert registry.list_projects() == []


def test_remove_nonexistent_is_noop():
    registry.remove("nope")  # should not raise


# ── Migrate V1 ──

def test_migrate_v1_copies_files(fake_v1):
    proj, v1 = fake_v1
    ctx = registry.migrate_v1(v1)
    # PROJECT.md should be copied
    assert (ctx.project_home / "PROJECT.md").exists()
    assert (ctx.project_home / "PROJECT.md").read_text() == "# My Project"
    # NORTH_STAR.md
    assert (ctx.project_home / "NORTH_STAR.md").exists()
    # sessions.json
    assert (ctx.project_home / "sessions.json").exists()


def test_migrate_v1_copies_memory(fake_v1):
    proj, v1 = fake_v1
    ctx = registry.migrate_v1(v1)
    assert (ctx.memory_dir / "backlog.md").exists()
    assert (ctx.memory_dir / "activity_log.md").exists()


def test_migrate_v1_separates_skills(fake_v1):
    proj, v1 = fake_v1
    ctx = registry.migrate_v1(v1)
    project_skills = ctx.project_home / "skills"
    # Domain skill should be in project skills
    assert (project_skills / "my-domain.md").exists()
    # Universal skill (coding.md) should NOT be in project skills
    assert not (project_skills / "coding.md").exists()


def test_migrate_v1_not_a_v1_dir_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        registry.migrate_v1(tmp_path)


def test_migrate_v1_explicit_project_root(fake_v1):
    proj, v1 = fake_v1
    # Create a different project root
    other_root = proj.parent / "other_project"
    other_root.mkdir()
    ctx = registry.migrate_v1(v1, name="other", project_root=other_root)
    assert ctx.project_root == other_root
    assert ctx.name == "other"


# ── Config merging ──

def test_project_json_config_merges(fake_project):
    ctx = registry.register("myproj", fake_project)
    # Write a project.json with overrides
    pj = ctx.project_home / "project.json"
    pj.write_text(json.dumps({"daily_limit_usd": 42.0, "model": "claude-haiku-4-5"}))
    # Re-get should merge
    ctx2 = registry.get("myproj")
    assert ctx2.config["daily_limit_usd"] == 42.0
    assert ctx2.config["model"] == "claude-haiku-4-5"
    # Defaults should still be there for unset keys
    assert ctx2.config["session_max_turns"] == 50
