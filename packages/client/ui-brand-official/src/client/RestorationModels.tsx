import { useEffect, useState } from 'react'
import { IconChevronDownOutlineRegular, Menu, type MenuEntry } from '@deepseek-ai/dsh-client-ui-primitives'
import type { InjectFace, PropsLocale, PropsRuntime } from '@deepseek-ai/dsh-client-ui-slots'
import css from './RestorationModels.module.css'

export const MODEL_LOCALE = 'restorationModels'

export const zh = {
  knowledge: '知识库',
  choose: '选择网络模型',
  selected: '网络模型，已选 {name}',
  builtins: '内置算例',
  clear: '清除模型选择',
  loading: '正在读取内置算例',
  empty: '暂无内置算例',
  retry: '内置算例读取失败，重试',
  retryEdit: '草稿已更新，请重新选择',
}

export const en = {
  knowledge: 'Knowledge base',
  choose: 'Select network model',
  selected: 'Network model, {name} selected',
  builtins: 'Built-in cases',
  clear: 'Clear model selection',
  loading: 'Loading built-in cases',
  empty: 'No built-in cases',
  retry: 'Could not load built-in cases. Retry',
  retryEdit: 'The draft changed. Select again',
} satisfies Record<keyof typeof zh, string>

declare module '@deepseek-ai/dsh-client-ui-slots' {
  interface LocaleNamespaceMap {
    restorationModels: keyof typeof zh
  }
}

interface RestorationModelControlsInjected {
  loadModels(signal: AbortSignal): Promise<readonly string[]>
  openKnowledge(): void
}

type Props = PropsRuntime<'conversation.input.right'> & PropsLocale<typeof MODEL_LOCALE>
  & InjectFace<RestorationModelControlsInjected>

type Catalog =
  | { state: 'loading' }
  | { state: 'failed' }
  | { state: 'ready'; models: readonly string[] }

const MODEL_HEADER = /^【网络模型：([^】\r\n]+)】[ \t]?/u
const CLEAR = 'clear-selection'
const RETRY = 'retry-catalog'

export function RestorationModelControls({ useInput, inputActions, t, loadModels, openKnowledge }: Props) {
  const { draft, draftRev, phase } = useInput(input => input)
  const [open, setOpen] = useState(false)
  const [catalog, setCatalog] = useState<Catalog>({ state: 'loading' })
  const [retry, setRetry] = useState(0)
  const [editFailed, setEditFailed] = useState(false)
  const header = MODEL_HEADER.exec(draft)
  const selected = header?.[1]
  const selectedLabel = selected?.match(/^内置\d+/u)?.[0] ?? selected
  const canSelect = phase === 'plain'

  useEffect(() => {
    if (!open) return
    const request = new AbortController()
    void loadModels(request.signal).then(models => {
      if (!request.signal.aborted) setCatalog({ state: 'ready', models })
    }, () => {
      if (!request.signal.aborted) setCatalog({ state: 'failed' })
    })
    return () => request.abort()
  }, [open, retry, loadModels])

  const items: MenuEntry[] = [{ id: 'builtins-label', type: 'label', text: t('builtins') }]
  if (catalog.state === 'failed') {
    items.push({ id: RETRY, label: t('retry') })
  } else if (catalog.state === 'loading') {
    items.push({ id: 'loading', label: t('loading'), disabled: true })
  } else if (catalog.models.length) {
    items.push(...catalog.models.map(name => ({ id: name, label: name })))
  } else {
    items.push({ id: 'empty', label: t('empty'), disabled: true })
  }
  if (editFailed) items.unshift({ id: 'draft-updated', type: 'label', text: t('retryEdit') })
  if (selected !== undefined) items.push({ id: CLEAR, label: t('clear') })

  function choose(name: string): void {
    if (name === RETRY) {
      setCatalog({ state: 'loading' })
      setRetry(value => value + 1)
      return
    }
    if (!canSelect) return
    if (name === selected || inputActions.insertText(
      name === CLEAR ? '' : `【网络模型：${name}】 `,
      { start: 0, end: header?.[0].length ?? 0, draftRev },
    )) {
      setEditFailed(false)
      setOpen(false)
    } else {
      setEditFailed(true)
    }
  }

  return (
    <span className={css.controls}>
      <button type="button" className={css.trigger} onClick={openKnowledge}>{t('knowledge')}</button>
      <Menu
        open={open && canSelect}
        anchor={(
          <button
            type="button"
            className={css.trigger}
            aria-label={selected === undefined ? t('choose') : t('selected', { name: selected })}
            title={selected}
            aria-haspopup="menu"
            aria-expanded={open && canSelect}
            disabled={!canSelect}
            onClick={() => { setEditFailed(false); setOpen(value => !value) }}
          >
            <span className={css.label}>{selectedLabel ?? t('choose')}</span>
            <IconChevronDownOutlineRegular size={12} aria-hidden />
          </button>
        )}
        items={items}
        selectedId={selected}
        onSelect={choose}
        onClose={() => { setOpen(false) }}
        align="end"
        side="top"
        portal
        dense
        autoFocus
      />
    </span>
  )
}

