import { ArrowDownRight, ArrowUpRight, CheckCircle2, CircleDashed, ListTodo } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { cn } from "@/lib/utils";
import type { DashboardStats } from "@/types/api";

interface StatsCardsProps {
  stats: DashboardStats;
}

const statItems = [
  {
    key: "totalTasks" as const,
    label: "Total Tasks",
    icon: ListTodo,
    trend: "+12%",
    trendUp: true,
  },
  {
    key: "inProgress" as const,
    label: "In Progress",
    icon: CircleDashed,
    trend: "+3",
    trendUp: true,
  },
  {
    key: "completed" as const,
    label: "Completed",
    icon: CheckCircle2,
    trend: "+8%",
    trendUp: true,
  },
  {
    key: "overdue" as const,
    label: "Overdue",
    icon: ArrowDownRight,
    trend: "-2",
    trendUp: false,
  },
];

export function StatsCards({ stats }: StatsCardsProps) {
  return (
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {statItems.map((item) => {
        const Icon = item.icon;
        const TrendIcon = item.trendUp ? ArrowUpRight : ArrowDownRight;
        return (
          <Card key={item.key} className="border-border/50 bg-card/50 backdrop-blur-sm">
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">
                {item.label}
              </CardTitle>
              <Icon className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold tracking-tight">{stats[item.key]}</div>
              <p className="mt-1 flex items-center gap-1 text-xs text-muted-foreground">
                <TrendIcon
                  className={cn(
                    "h-3 w-3",
                    item.trendUp ? "text-emerald-500" : "text-amber-500",
                  )}
                />
                <span className={item.trendUp ? "text-emerald-600 dark:text-emerald-400" : "text-amber-600 dark:text-amber-400"}>
                  {item.trend}
                </span>
                <span>from last week</span>
              </p>
            </CardContent>
          </Card>
        );
      })}
    </div>
  );
}
