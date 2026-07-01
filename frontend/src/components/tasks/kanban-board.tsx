"use client";

import { Plus } from "lucide-react";
import { useState } from "react";

import { TaskCard } from "@/components/tasks/task-card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ScrollArea } from "@/components/ui/scroll-area";
import { KANBAN_COLUMNS } from "@/lib/demo-data";
import { cn } from "@/lib/utils";
import type { Task, TaskStatus } from "@/types/api";

interface KanbanBoardProps {
  tasks: Task[];
  projectKey?: string;
  isReadOnly?: boolean;
  onCreateTask?: (status: TaskStatus, title: string) => Promise<void>;
  onMoveTask?: (taskId: string, status: TaskStatus) => Promise<void>;
}

export function KanbanBoard({
  tasks,
  projectKey,
  isReadOnly = false,
  onCreateTask,
  onMoveTask,
}: KanbanBoardProps) {
  const [draftColumn, setDraftColumn] = useState<TaskStatus | null>(null);
  const [draftTitle, setDraftTitle] = useState("");
  const [draggedTaskId, setDraggedTaskId] = useState<string | null>(null);

  const tasksByStatus = KANBAN_COLUMNS.reduce(
    (acc, col) => {
      acc[col.id] = tasks.filter((t) => t.status === col.id);
      return acc;
    },
    {} as Record<TaskStatus, Task[]>,
  );

  async function handleCreateTask(status: TaskStatus) {
    const title = draftTitle.trim();
    if (!title || !onCreateTask) return;

    await onCreateTask(status, title);
    setDraftTitle("");
    setDraftColumn(null);
  }

  return (
    <div className="flex h-full gap-4 overflow-x-auto pb-4">
      {KANBAN_COLUMNS.map((column) => {
        const columnTasks = tasksByStatus[column.id] ?? [];
        return (
          <div
            key={column.id}
            onDragOver={(event) => {
              if (isReadOnly || !onMoveTask) return;
              event.preventDefault();
            }}
            onDrop={async (event) => {
              event.preventDefault();
              if (isReadOnly || !onMoveTask || !draggedTaskId) return;
              await onMoveTask(draggedTaskId, column.id);
              setDraggedTaskId(null);
            }}
            className="flex w-[300px] shrink-0 flex-col rounded-xl border border-border/50 bg-muted/30"
          >
            <div className="flex items-center justify-between border-b border-border/50 px-3 py-2.5">
              <div className="flex items-center gap-2">
                <span className={cn("h-2 w-2 rounded-full", column.color)} />
                <span className="text-sm font-medium">{column.label}</span>
                <span className="rounded-full bg-muted px-2 py-0.5 text-xs text-muted-foreground">
                  {columnTasks.length}
                </span>
              </div>
              <Button
                variant="ghost"
                size="icon"
                className="h-7 w-7"
                disabled={isReadOnly || !onCreateTask}
                onClick={() => {
                  setDraftColumn((current) => (current === column.id ? null : column.id));
                  setDraftTitle("");
                }}
              >
                <Plus className="h-4 w-4" />
              </Button>
            </div>

            <ScrollArea className="flex-1 px-2 py-2">
              <div className="flex flex-col gap-2">
                {draftColumn === column.id ? (
                  <form
                    className="rounded-lg border border-border/60 bg-card/90 p-2 shadow-sm"
                    onSubmit={(event) => {
                      event.preventDefault();
                      void handleCreateTask(column.id);
                    }}
                  >
                    <Input
                      autoFocus
                      value={draftTitle}
                      onChange={(event) => setDraftTitle(event.target.value)}
                      placeholder="Task title"
                      className="h-8"
                    />
                    <div className="mt-2 flex justify-end gap-2">
                      <Button
                        type="button"
                        variant="ghost"
                        size="sm"
                        onClick={() => setDraftColumn(null)}
                      >
                        Cancel
                      </Button>
                      <Button type="submit" size="sm" disabled={!draftTitle.trim()}>
                        Add
                      </Button>
                    </div>
                  </form>
                ) : null}
                {columnTasks.map((task) => (
                  <TaskCard
                    key={task.id}
                    task={task}
                    projectKey={projectKey}
                    draggable={!isReadOnly && Boolean(onMoveTask)}
                    onDragStart={() => setDraggedTaskId(task.id)}
                    onDragEnd={() => setDraggedTaskId(null)}
                  />
                ))}
                {columnTasks.length === 0 ? (
                  <div className="flex h-24 items-center justify-center rounded-lg border border-dashed border-border/60 text-xs text-muted-foreground">
                    No tasks
                  </div>
                ) : null}
              </div>
            </ScrollArea>
          </div>
        );
      })}
    </div>
  );
}
