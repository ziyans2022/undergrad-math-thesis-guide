/**
 * Offline self-check for the dsh plugin package (no DSH install needed):
 *   - package.json declares dsh.bundle.patch and the patch file inserts this package by name
 *   - the plugin module loads, exports name/inject/apply, and registers exactly one valid skill
 *     on a mock `ctx.skills` (kebab-case name, non-empty description and body, directory resourceBase)
 *   - every relative file the SKILL.md body points at exists in the bundled skill directory
 *   - no __pycache__ / .pyc in the bundled skill
 */
import assert from 'node:assert/strict'
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs'
import { join, dirname } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const pkg = JSON.parse(readFileSync(join(root, 'package.json'), 'utf8'))

assert.equal(typeof pkg.dsh?.bundle?.patch, 'string', 'package.json must declare dsh.bundle.patch')
const patch = readFileSync(join(root, pkg.dsh.bundle.patch), 'utf8')
assert.match(patch, /^- insert:/m, 'cordis.patch.yml must start with an insert row')
const patchName = /^\s+name:\s*'?([^'\n]+?)'?\s*$/m.exec(patch)?.[1]
assert.equal(patchName, pkg.name, 'cordis.patch.yml `name` must equal the package name')

const mod = await import(pathToFileURL(join(root, pkg.main)).href)
assert.equal(typeof mod.apply, 'function', 'plugin must export apply()')
assert.equal(typeof mod.name, 'string')
assert.deepEqual(mod.inject, ['skills'])
const patchId = /^\s+- id:\s*'?([^'\n]+?)'?\s*$/m.exec(patch)?.[1]
assert.equal(patchId, mod.name, 'cordis.patch.yml `id` should equal the exported plugin name')

const registered = []
mod.apply({ skills: { register: (s) => { registered.push(s); return () => {} } } })
assert.equal(registered.length, 1, 'exactly one skill registered')
const s = registered[0]
assert.match(s.name, /^[a-z0-9]+(?:-[a-z0-9]+)*$/, 'skill name must be kebab-case')
assert.ok(s.description.length > 0 && !s.description.includes('\n'), 'description: one non-empty line')
assert.ok(s.content.length > 1000 && !s.content.startsWith('---'), 'content: frontmatter stripped, body present')
assert.equal(s.resourceBase?.kind, 'directory')
assert.ok(existsSync(join(s.resourceBase.path, 'SKILL.md')), 'resourceBase points at the skill directory')

const skillDir = s.resourceBase.path
const refs = new Set()
for (const m of s.content.matchAll(/(?:\]\(|`)((?:references|examples|assets|scripts|tests)\/[^)`\s#]+)/g)) refs.add(m[1])
const missing = [...refs].filter((r) => !existsSync(join(skillDir, r)))
assert.deepEqual(missing, [], `SKILL.md references missing files: ${missing.join(', ')}`)

const walk = (d) => readdirSync(d).flatMap((f) => {
  const p = join(d, f)
  return statSync(p).isDirectory() ? [p, ...walk(p)] : [p]
})
const junk = walk(skillDir).filter((p) => /__pycache__|\.pyc$/.test(p))
assert.deepEqual(junk, [], 'bundled skill must not contain __pycache__/.pyc')

console.log(`ok  ${pkg.name}@${pkg.version} registers skill "${s.name}" (${s.content.length} chars body, ${refs.size} referenced files present)`)
