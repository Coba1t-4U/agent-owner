import type { SidebarBrandMarkOwnerProps } from '@deepseek-ai/dsh-client-ui-sidebar/client'

/** 侧栏品牌图标：绿底白闪电。 */
function BoltMark({ size, className }: { size: number; className?: string | undefined }) {
  return (
    <svg className={className} width={size} height={size} viewBox="0 0 40 40" role="img" aria-label="新型配电系统恢复智能体">
      <rect x="1" y="1" width="38" height="38" rx="10" fill="#1f7a4d" />
      <path d="M23.2 5.5 11.5 22.5h7.2l-1.9 12 11.7-17.5h-7.2l1.9-11.5Z" fill="#f4fbf6" />
    </svg>
  )
}

export function OfficialBrandMark({ size }: SidebarBrandMarkOwnerProps) {
  return <BoltMark size={size} />
}

export function OfficialBrandName() {
  return <span style={{ fontWeight: 500, fontSize: 13, whiteSpace: 'nowrap' }}>
    新型配电系统恢复智能体
  </span>
}

export function OfficialHeroMark({ size, className }: { size: number; className?: string | undefined }) {
  return <BoltMark size={size + 12} className={className} />
}
