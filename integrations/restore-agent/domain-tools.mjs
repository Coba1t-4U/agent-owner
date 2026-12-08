export const inject = ['tools']

const restorationTools = new Set([
  'mcp__restore__restore_workflow',
  'mcp__restore__restore_capabilities',
  'mcp__restore__restore_list_cases',
  'mcp__restore__restore_validate_inputs',
  'mcp__restore__restore_analyze',
  'mcp__restore__restore_query_results',
  'mcp__restore__restore_replan_from_feedback',
  'mcp__restore__restore_kb_search',
  'schedule_create',
  'schedule_delete',
  'schedule_list',
  'schedule_update',
])

export function apply(ctx) {
  ctx.tools.guard(({ name }) => restorationTools.has(name)
    ? undefined
    : '恢复智能体仅执行配电系统恢复业务工具。')
}
