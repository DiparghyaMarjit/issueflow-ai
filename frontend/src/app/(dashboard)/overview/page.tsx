"use client";

import { DashboardHeader } from "@/components/layout/dashboard-header";
import { QuickTaskList, RecentActivity } from "@/components/dashboard/recent-activity";
import { StatsCards } from "@/components/dashboard/stats-cards";
import { useCurrentUser } from "@/hooks/use-auth";
import { useTasks, useWorkspaceSelection } from "@/hooks/use-dashboard";
import { DEMO_TASKS } from "@/lib/demo-data";
import type { DashboardStats, Task } from "@/types/api";

function computeStats(tasks: Task[]): DashboardStats {
  return {
    totalTasks: tasks.length,
    inProgress: tasks.filter((t) => t.status === "in_progress").length,
    completed: tasks.filter((t) => t.status === "done").length,
    overdue: tasks.filter((t) => t.priority === "highest" && t.status !== "done").length,
  };
}

export default function OverviewPage() {
  const { data: user } = useCurrentUser();
  const { project, isLoading } = useWorkspaceSelection();
  const { data: apiTasks } = useTasks(project?.id);
  const tasks = project ? (apiTasks ?? []) : DEMO_TASKS;
  const stats = computeStats(tasks);
  const priorityTasks = tasks
    .filter((t) => ["highest", "high"].includes(t.priority))
    .map((t) => ({
      id: t.id,
      title: t.title,
      status: t.status,
      priority: t.priority,
    }));

  const firstName = user?.full_name?.split(" ")[0] ?? "there";

  return (
    <>
      <DashboardHeader
        title="Overview"
        description={
          isLoading
            ? "Loading your workspace..."
            : `Welcome back, ${firstName}. Here's what's happening.`
        }
      />
      <main className="space-y-6 p-4 lg:p-6">
        <StatsCards stats={stats} />

        <div className="grid gap-6 lg:grid-cols-5">
          <div className="lg:col-span-3">
            <QuickTaskList tasks={priorityTasks} />
          </div>
          <div className="lg:col-span-2">
            <RecentActivity />
          </div>
        </div>
      </main>
    </>
  );
}
