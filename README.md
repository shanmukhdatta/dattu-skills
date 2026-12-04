# Dattu Skills

Reusable agent skills for research, engineering design and software development. Each skill is a self-contained directory with a `SKILL.md` entry point, focused references, output templates and optional executable helpers. Project-specific ideas, requirements and decisions stay in their own repositories.

## Skills

| Skill | When to use | Output |
|---|---|---|
| [objective-to-architecture](skills/objective-to-architecture/SKILL.md) | Turn a project idea and requirements into an independently reviewed design before coding | Objective register, research evidence, architecture, implementation plan, decisions and resumable checkpoints |

Current release of objective-to-architecture: V3, evidence schema 2. The original package was developed in [Ziridium](https://github.com/shanmukhdatta/Ziridium/tree/f31c69824356a74dbfc284de17d09068fdf682d4/.agents/skills/objective-to-architecture). This repository is now its canonical home.

## Prerequisites

- Git and Python 3.10+; the bundled tools use the standard library. Use macOS/Linux (or a compatible POSIX environment such as WSL) for journal locking.
- An agent harness that supports reading skill files, local files, running commands and research. Real fresh-context subagent dispatch and primary-source access are required for independent approval. Verify support in your installed Codex, Antigravity or other harness; skill discovery and invocation vary.
- For a new project: a nonempty `IDEA.md` (or `idea.md`), plus any authoritative requirements, constraints, evaluation contracts, references and prior decisions. Supply original source materials where required. No fixed objective count.

## Install

Clone this catalog separately from your projects:

```sh
git clone https://github.com/shanmukhdatta/dattu-skills.git "$HOME/dattu-skills"
```

From the target project root, install a local copy. The following refuses to overwrite an existing skill:

```sh
mkdir -p .agents/skills
test ! -e .agents/skills/objective-to-architecture &&
  cp -R "$HOME/dattu-skills/skills/objective-to-architecture" .agents/skills/
```

Alternatively use your harness's documented global skill location, or explicitly point the agent to the SKILL.md in your cloned catalog. Keep the complete folder, including scripts and templates. For reproducibility, record the catalog commit (`git -C "$HOME/dattu-skills" rev-parse HEAD`); pin a known revision when resuming existing work. Do not overwrite a local installation with a newer version mid-review. Keep local installations and `.planning/` recovery journals out of project Git when the catalog is the source of truth.

## Use objective-to-architecture

Open the project root in your agent. Invoke `$objective-to-architecture` in Codex when discovered, or use this explicit prompt in any compatible harness:

> Run the objective-to-architecture skill for this project. Read its SKILL.md and the project idea, authoritative requirements and constraints. Derive/validate objectives and initialize missing planning documents. Conduct independent research, architecture integration, review and validated checkpoints for the eligible frontier. Report blockers and stop before implementation.

The workflow creates or preserves `OBJECTIVES.md`, `PLANNING_CONFIG.json`, `PLAN.md`, `ARCHITECTURE.md`, `PROGRESS.md`, `GLOSSARY.md`, `research/`, `decisions/` and `issues/`. The agent derives objectives; the Python initializer does not invent them. The project config and optional domain profile define additional review gates. See the [skill guide](skills/objective-to-architecture/README.md) and [project setup](skills/objective-to-architecture/references/project-setup.md).

## Validate and resume

From the project root, after local installation:

```sh
SKILL=.agents/skills/objective-to-architecture
python3 "$SKILL/scripts/planning_validator.py" --root .
python3 "$SKILL/scripts/planning_checkpoint.py" --root . recover
python3 -m unittest discover -s "$SKILL/scripts" -p 'test_planning.py' -v
```

For publication, stage only intended planning files and use the checkpoint helper with `--root . publish --stage STAGE_DIR`. See the execution protocol for transaction/recovery rules. Do not fabricate review evidence or bypass required gates.

The V3 package passed 40 structural regression tests during its original development; native V3 multi-agent execution still needs a short supervised pilot. Structural checks do not establish source truth, actual independence or successful application behavior. Missing mandatory evidence or independent agents must block approval.

## Repository layout

```text
dattu-skills/
├── README.md
└── skills/
    └── objective-to-architecture/
        ├── SKILL.md
        ├── README.md
        ├── references/
        ├── templates/
        └── scripts/
```

Add future skills under `skills/<skill-name>/`, each with its own clear trigger, instructions, completion criteria, prerequisites and tests where applicable. Keep project context and credentials outside reusable skills. This catalog is inspired by Matt Pocock's skill organization; it is not his official repository.
