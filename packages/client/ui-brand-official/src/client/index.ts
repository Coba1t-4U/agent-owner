/** 新型配电系统恢复智能体：品牌 + 库 / 任务与结果 / 技能 三个侧栏面板。 */
import type { Context as ClientContext } from '@deepseek-ai/cordis'
import type {} from '@deepseek-ai/dsh-client-locale/client'
import type {} from '@deepseek-ai/dsh-client-ui-renderer/client'
import type {} from '@deepseek-ai/dsh-client-ui-sidebar/client'
import type { MainPanelId } from '@deepseek-ai/dsh-client-ui-layout/client'
import type {} from '@deepseek-ai/dsh-client-ui-conversation/client'
import { createElement } from 'react'
import { MODEL_LOCALE, RestorationModelControls, en, zh } from './RestorationModels.tsx'
import { OfficialBrandMark, OfficialBrandName, OfficialHeroMark } from './Brand.tsx'

/** Required services: UI slot registry. */
export const inject = ['slots', 'layout', 'locale']

const PANEL_BASE = 'http://127.0.0.1:8811'

async function loadBuiltinModels(signal: AbortSignal): Promise<readonly string[]> {
  const reply = await fetch(PANEL_BASE + '/builtin-models', { signal, credentials: 'omit' })
  if (!reply.ok) throw new Error(`Built-in model catalog returned ${reply.status}`)
  const payload: { models?: unknown } = await reply.json()
  if (!Array.isArray(payload.models) || payload.models.some(name => typeof name !== 'string')) {
    throw new Error('Invalid built-in model catalog')
  }
  return payload.models
}

function frame(path: string, title: string) {
  return () => createElement('iframe', {
    src: PANEL_BASE + path,
    style: { width: '100%', height: '100%', border: 0, display: 'block' },
    title,
  })
}

function icon(text: string) {
  return () => createElement('span', { style: { fontSize: 15, lineHeight: '1.2' } }, text)
}

function action(label: string, onClick: () => void, accessibleLabel = label) {
  return createElement('button', {
    type: 'button',
    onClick,
    'aria-label': accessibleLabel,
    style: {
      background: 'transparent',
      border: 0,
      borderRadius: 8,
      color: 'inherit',
      cursor: 'pointer',
      fontSize: 13,
      padding: '6px 8px',
      whiteSpace: 'nowrap',
    },
  }, label)
}

const PANELS = [
  { id: 'restore-plugins', path: '/plugins', label: '插件', order: 10, glyph: '✣' },
  { id: 'kb', path: '/kb', label: '库', order: 20, glyph: '▤' },
  { id: 'tasks', path: '/tasks', label: '任务与结果', order: 30, glyph: '◫' },
  { id: 'skills', path: '/skills', label: '技能', order: 40, glyph: '✧' },
  { id: 'restore-more', path: '/more', label: '更多', order: 70, glyph: '⋯' },
] as const

export function apply(ctx: ClientContext): void {
  ctx.effect(() => ctx.locale.register(MODEL_LOCALE, { zh, en }), 'restoration-models: dictionaries')
  ctx.slots.inject('sidebar.brand.mark', () =>
    ctx.slots.inject('sidebar.brand.name', function* () {
      yield ctx.slots.register({ name: 'sidebar.brand.mark' }, OfficialBrandMark)
      yield ctx.slots.register({ name: 'sidebar.brand.name' }, OfficialBrandName)
    }))
  ctx.slots.inject('conversation.hero.brand.mark', () =>
    ctx.slots.register({ name: 'conversation.hero.brand.mark' }, OfficialHeroMark))

  const knowledge = 'restore-knowledge' as MainPanelId
  const more = 'restore-more' as MainPanelId
  ctx.slots.inject('main', function* () {
    yield ctx.slots.register({ name: 'main', key: knowledge }, frame('/kb?tab=knowledge', '知识库'))
  })
  ctx.slots.inject('conversation.input.right', () =>
    ctx.slots.register({
      name: 'conversation.input.right',
      id: 'restore-resources',
      locale: MODEL_LOCALE,
      inject: () => ({ loadModels: loadBuiltinModels, openKnowledge: () => ctx.layout.selectPanel(knowledge) }),
    }, RestorationModelControls))
  ctx.slots.inject('sidebar.footer.action', () =>
    ctx.slots.register({ name: 'sidebar.footer.action', id: 'restore-more-footer' },
      ({ wide }) => action(wide ? '⋯  更多' : '⋯', () => ctx.layout.selectPanel(more), '更多')))

  for (const panel of PANELS) {
    const id = panel.id as MainPanelId
    ctx.slots.inject('main', () =>
      ctx.slots.register({ name: 'main', key: id }, frame(panel.path, panel.label)))
    ctx.slots.inject('sidebar.panellist', () =>
      ctx.slots.register({
        name: 'sidebar.panellist', id, order: panel.order, label: () => panel.label,
      }, icon(panel.glyph)))
  }
}
