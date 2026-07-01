import type { TaskPriority, TaskStatus, TaskType } from "@/types/api";
import { cn } from "@/lib/utils";

const statusConfig: Record<TaskStatus, { label: string; className: string }> = {
  backlog: { label: "Backlog", className: "bg-zinc-500/15 text-zinc-600 dark:text-zinc-400" },
  todo: { label: "To Do", className: "bg-blue-500/15 text-blue-600 dark:text-blue-400" },
  in_progress: { label: "In Progress", className: "bg-amber-500/15 text-amber-600 dark:text-amber-400" },
  in_review: { label: "In Review", className: "bg-purple-500/15 text-purple-600 dark:text-purple-400" },
  done: { label: "Done", className: "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400" },
  cancelled: { label: "Cancelled", className: "bg-red-500/15 text-red-600 dark:text-red-400" },
};

const priorityConfig: Record<TaskPriority, { label: string; dot: string }> = {
  lowest: { label: "Lowest", dot: "bg-zinc-400" },
  low: { label: "Low", dot: "bg-zinc-500" },
  medium: { label: "Medium", dot: "bg-amber-500" },
  high: { label: "High", dot: "bg-orange-500" },
  highest: { label: "Highest", dot: "bg-red-500" },
};

const typeConfig: Record<TaskType, string> = {
  epic: "EPIC",
  story: "STORY",
  task: "TASK",
  bug: "BUG",
  subtask: "SUB",
};

interface TaskStatusBadgeProps {
  status: TaskStatus;
  className?: string;
}

export function TaskStatusBadge({ status, className }: TaskStatusBadgeProps) {
  const config = statusConfig[status];
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-md px-2 py-0.5 text-[11px] font-medium",
        config.className,
        className,
      )}
    >
      {config.label}
    </span>
  );
}

interface TaskPriorityIndicatorProps {
  priority: TaskPriority;
}

export function TaskPriorityIndicator({ priority }: TaskPriorityIndicatorProps) {
  const config = priorityConfig[priority];
  return (
    <span className="inline-flex items-center gap-1.5 text-xs text-muted-foreground" title={config.label}>
      <span className={cn("h-2 w-2 rounded-full", config.dot)} />
    </span>
  );
}

interface TaskTypeLabelProps {
  type: TaskType;
}

export function TaskTypeLabel({ type }: TaskTypeLabelProps) {
  return (
    <span className="font-mono text-[10px] font-semibold tracking-wider text-muted-foreground">
      {typeConfig[type]}
    </span>
  );
}

export { statusConfig, priorityConfig, typeConfig };
