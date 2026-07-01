"use client";

import { DashboardHeader } from "@/components/layout/dashboard-header";
import { KanbanBoard } from "@/components/tasks/kanban-board";
import { Badge } from "@/components/ui/badge";
import {
  useCreateTask,
  useTasks,
  useUpdateTaskStatus,
  useWorkspaceSelection,
} from "@/hooks/use-dashboard";
import { DEMO_TASKS } from "@/lib/demo-data";

export default function BoardPage() {
  const { organization, project, isLoading } = useWorkspaceSelection();
  const { data: apiTasks } = useTasks(project?.id);
  const createTask = useCreateTask(project?.id);
  const updateTaskStatus = useUpdateTaskStatus(project?.id);
  const hasProject = Boolean(project);
  const tasks = hasProject ? (apiTasks ?? []) : DEMO_TASKS;

  return (
    <>
      <DashboardHeader
        title="Board"
        description={
          hasProject
            ? `${project?.name} task flow`
            : "Create an organization and project to start tracking real work"
        }
      />
      <main className="flex h-[calc(100vh-3.5rem)] flex-col p-4 lg:p-6">
        <div className="mb-4 flex items-center gap-2">
          <Badge variant="outline" className="font-mono text-xs">
            {project?.key ?? "DEMO"}
          </Badge>
          <span className="text-sm text-muted-foreground">
            {isLoading
              ? "Loading workspace..."
              : organization && project
                ? `${organization.name} - ${tasks.length} tasks`
                : "Demo board"}
          </span>
        </div>
        <KanbanBoard
          tasks={tasks}
          projectKey={project?.key ?? "DEMO"}
          isReadOnly={!hasProject}
          onCreateTask={
            hasProject
              ? async (status, title) => {
                  await createTask.mutateAsync({ title, status });
                }
              : undefined
          }
          onMoveTask={
            hasProject
              ? async (taskId, status) => {
                  await updateTaskStatus.mutateAsync({ taskId, status });
                }
              : undefined
          }
        />
      </main>
    </>
  );
}
