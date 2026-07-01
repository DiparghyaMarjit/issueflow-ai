"use client";

import { MessageSquare, MoreHorizontal } from "lucide-react";

import { TaskPriorityIndicator, TaskTypeLabel } from "@/components/tasks/task-badges";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { cn, formatRelativeTime } from "@/lib/utils";
import type { Task } from "@/types/api";

interface TaskCardProps {
  task: Task;
  projectKey?: string;
  className?: string;
  draggable?: boolean;
  onClick?: () => void;
  onDragStart?: () => void;
  onDragEnd?: () => void;
}

export function TaskCard({
  task,
  projectKey = "IF",
  className,
  draggable = false,
  onClick,
  onDragStart,
  onDragEnd,
}: TaskCardProps) {
  return (
    <Card
      className={cn(
        "group cursor-pointer border-border/60 bg-card/90 p-3 shadow-sm transition-all hover:border-primary/30 hover:shadow-md",
        draggable && "active:cursor-grabbing",
        className,
      )}
      draggable={draggable}
      onClick={onClick}
      onDragStart={onDragStart}
      onDragEnd={onDragEnd}
    >
      <div className="mb-2 flex items-start justify-between gap-2">
        <div className="flex items-center gap-2">
          <TaskTypeLabel type={task.task_type} />
          <span className="font-mono text-[10px] text-muted-foreground">
            {projectKey}-{task.id.slice(0, 4).toUpperCase()}
          </span>
        </div>
        <div className="flex items-center gap-1 opacity-0 transition-opacity group-hover:opacity-100">
          <TaskPriorityIndicator priority={task.priority} />
          <Button variant="ghost" size="icon" className="h-6 w-6">
            <MoreHorizontal className="h-3.5 w-3.5" />
          </Button>
        </div>
      </div>

      <p className="mb-3 text-sm font-medium leading-snug text-foreground">{task.title}</p>

      {task.ai_summary ? (
        <p className="mb-3 line-clamp-2 text-xs text-muted-foreground">{task.ai_summary}</p>
      ) : null}

      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          {task.story_points !== null ? (
            <span className="rounded bg-muted px-1.5 py-0.5 font-mono text-[10px] text-muted-foreground">
              {task.story_points}pt
            </span>
          ) : null}
          {task.description ? (
            <MessageSquare className="h-3.5 w-3.5 text-muted-foreground/60" />
          ) : null}
        </div>
        <span className="text-[10px] text-muted-foreground">
          {formatRelativeTime(task.updated_at)}
        </span>
      </div>
    </Card>
  );
}
