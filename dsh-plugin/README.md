# dsh-undergrad-math-thesis

A [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) (dsh) plugin that registers the **`undergrad-math-thesis-guide`** skill, version **v2.6.1**, from this repository.

本插件把 undergrad-math-thesis-guide 技能（v2.6.1）注册到 DeepSeek Harness：面向数学师范、信计、统计与基础数学专业的本科毕业论文导师，从选题一直到答辩。

## What it does

On load, the plugin reads `skills/undergrad-math-thesis-guide/SKILL.md` and registers it on the dsh skill registry (`ctx.skills.register`). The skill then appears in every session's skill catalog and can be invoked by describing a thesis task or by name. The bundled `references/`, `examples/`, `assets/templates/` and `scripts/` stay on disk next to `SKILL.md` and are read on demand through the skill's resource base.

The skill supervises undergraduate mathematics theses in math education, information and computing science, statistics, and pure/applied mathematics: topic selection, opening report, literature review, outline, chapter writing, proof checking, algorithm and statistics experiments, reproducible code, review, revision and defense.

The bundled skill is exactly `git archive v2.6.1` of this repository (without `__pycache__`/`.pyc`). Newer skill releases on `main` (v2.7, v2.8) are not part of this package.

## Install

```sh
dsh plugin --profile web add -w https://github.com/ziyans2022/undergrad-math-thesis-guide/releases/download/dsh-plugin-v2.6.1/dsh-undergrad-math-thesis-2.6.1.tgz
```

Restart the profile afterwards if the skill does not appear in the catalog right away.

## Layout

```
dsh-plugin/
├── package.json          # dsh.bundle.patch → cordis.patch.yml
├── cordis.patch.yml      # inserts the plugin row (id/name: dsh-undergrad-math-thesis)
├── index.js              # registers the skill on ctx.skills
├── locale/{en,zh}.json   # plugin manager title/description
├── skills/undergrad-math-thesis-guide/   # skill v2.6.1 (SKILL.md, references, examples, assets, scripts, tests)
└── scripts/
    ├── check.mjs         # offline self-check (manifest, patch, mock registration, referenced files)
    └── sync-skill.sh     # re-create the bundled skill from a git tag
```

## Development

```sh
npm run check                       # offline package self-check
npm test                            # self-check + the skill's own unittest suite
npm pack                            # → dsh-undergrad-math-thesis-2.6.1.tgz
```

The template scripts under `assets/templates/` need NumPy; without it the related tests are skipped.

## License

MIT © Ziyan Song
