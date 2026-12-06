/**
 * Load the packed plugin against the real dsh skill registry (no full DSH needed).
 *
 *   mkdir /tmp/smoke && cd /tmp/smoke && npm init -y
 *   npm install --legacy-peer-deps <path>/dsh-undergrad-math-thesis-2.6.1.tgz \
 *     @deepseek-ai/dsh-skill@0.2.3-alpha.4 @deepseek-ai/cordis@4.2.0-alpha.3 \
 *     @deepseek-ai/dsh-llm@0.2.3-alpha.4 @deepseek-ai/dsh-error@0.2.3-alpha.4 @deepseek-ai/dsh-scope@0.2.3-alpha.4
 *   cp <path>/scripts/registry-smoke.mjs . && node registry-smoke.mjs
 */
import assert from 'node:assert/strict'
import { Context } from '@deepseek-ai/cordis'
import SkillRegistry from '@deepseek-ai/dsh-skill'
import * as plugin from 'dsh-undergrad-math-thesis'

const ctx = new Context()
ctx.plugin(SkillRegistry)
await ctx.plugin(plugin)
await new Promise((r) => setTimeout(r, 300))
const list = await ctx.skills.list()
const entry = list.find((s) => s.name === 'undergrad-math-thesis-guide')
assert.ok(entry, 'skill is in the catalog')
assert.equal(entry.provider, 'dsh-undergrad-math-thesis')
const def = await ctx.skills.get('undergrad-math-thesis-guide')
assert.ok(def?.content.length > 1000, 'skill body loads')
console.log(`ok  catalog has ${entry.name} (provider ${entry.provider}, ${JSON.stringify(entry.invocation)}), body ${def.content.length} chars, resourceBase ${def.resourceBase.path}`)
