/** Product-neutral running status glyph for the restore-agent desktop fork. */
import css from './ChatView.module.css'

export function RunningWhaleTail() {
  return (
    <span className={css.runningIcon} aria-hidden="true">
      <svg width="100%" height="100%" viewBox="0 0 16 16" fill="none">
        <circle cx="8" cy="8" r="7" stroke="currentColor" strokeWidth="1" />
        <path d="M8.9 2.5 5 8.4h2.8l-.7 5.1 4-6.1H8.5l.4-4.9Z" fill="currentColor" />
      </svg>
    </span>
  )
}
