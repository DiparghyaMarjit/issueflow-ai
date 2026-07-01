"use client";

import { Filter } from "lucide-react";

import { DashboardHeader } from "@/components/layout/dashboard-header";
import { TaskPriorityIndicator, TaskStatusBadge, TaskTypeLabel } from "@/components/tasks/task-badges";
import { Button } from "@/components/ui/button";
import { useTasks, useWorkspaceSelection } from "@/hooks/use-dashboard";
import { DEMO_TASKS } from "@/lib/demo-data";
import { formatRelativeTime } from "@/lib/utils";

export default function BacklogPage() {
  const { project } = useWorkspaceSelection();
  const { data: apiTasks } = useTasks(project?.id);
  const tasks = project ? (apiTasks ?? []) : DEMO_TASKS;
  const backlogTasks = tasks.filter((t) => t.status === "backlog" || t.status === "todo");

  return (
    <>
      <DashboardHeader title="Backlog" description="Prioritized list of upcoming work" />
      <main className="p-4 lg:p-6">
        <div className="mb-4 flex items-center justify-between">
          <p className="text-sm text-muted-foreground">
            {project ? `${project.name} - ${backlogTasks.length} items` : `${backlogTasks.length} demo items`}
          </p>
          <Button variant="outline" size="sm" className="gap-1.5">
            <Filter className="h-3.5 w-3.5" />
            Filter
          </Button>
        </div>

        <div className="overflow-hidden rounded-xl border border-border/50 bg-card/50">
          <div className="grid grid-cols-[1fr_auto_auto_auto_auto] gap-4 border-b border-border/50 bg-muted/30 px-4 py-2.5 text-xs font-medium text-muted-foreground">
            <span>Task</span>
            <span className="hidden sm:block">Type</span>
            <span>Status</span>
            <span className="hidden md:block">Priority</span>
            <span className="hidden lg:block">Updated</span>
          </div>
          {backlogTasks.map((task) => (
            <div
              key={task.id}
              className="grid grid-cols-[1fr_auto_auto_auto_auto] items-center gap-4 border-b border-border/30 px-4 py-3 transition-colors last:border-0 hover:bg-muted/30"
            >
              <div className="min-w-0">
                <p className="truncate text-sm font-medium">{task.title}</p>
                {task.ai_summary ? (
                  <p className="mt-0.5 truncate text-xs text-muted-foreground">{task.ai_summary}</p>
                ) : null}
              </div>
              <div className="hidden sm:block">
                <TaskTypeLabel type={task.task_type} />
              </div>
              <TaskStatusBadge status={task.status} />
              <div className="hidden md:block">
                <TaskPriorityIndicator priority={task.priority} />
              </div>
              <span className="hidden text-xs text-muted-foreground lg:block">
                {formatRelativeTime(task.updated_at)}
              </span>
            </div>
          ))}
          {backlogTasks.length === 0 ? (
            <div className="px-4 py-8 text-center text-sm text-muted-foreground">
              No backlog tasks yet.
            </div>
          ) : null}
        </div>
      </main>
    </>
  );
}
