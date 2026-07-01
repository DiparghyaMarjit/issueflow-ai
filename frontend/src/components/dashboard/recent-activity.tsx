import { Activity } from "lucide-react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { DEMO_ACTIVITIES } from "@/lib/demo-data";
import { cn } from "@/lib/utils";

export function RecentActivity() {
  return (
    <Card className="border-border/50 bg-card/50 backdrop-blur-sm">
      <CardHeader className="pb-3">
        <CardTitle className="flex items-center gap-2 text-base font-semibold">
          <Activity className="h-4 w-4 text-primary" />
          Recent Activity
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {DEMO_ACTIVITIES.map((item, index) => (
          <div key={item.id} className="flex gap-3">
            <div className="relative flex flex-col items-center">
              <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-primary/10 text-xs font-medium text-primary">
                {item.user
                  .split(" ")
                  .map((n) => n[0])
                  .join("")}
              </div>
              {index < DEMO_ACTIVITIES.length - 1 ? (
                <div className="mt-1 w-px flex-1 bg-border" />
              ) : null}
            </div>
            <div className="min-w-0 flex-1 pb-4">
              <p className="text-sm">
                <span className="font-medium">{item.user}</span>{" "}
                <span className="text-muted-foreground">{item.action}</span>{" "}
                <span className="font-medium">{item.target}</span>
              </p>
              {item.detail ? (
                <p className="mt-0.5 text-xs text-muted-foreground">{item.detail}</p>
              ) : null}
              <p className="mt-1 text-xs text-muted-foreground">{item.time}</p>
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  );
}

interface QuickTaskListProps {
  tasks: { id: string; title: string; status: string; priority: string }[];
}

export function QuickTaskList({ tasks }: QuickTaskListProps) {
  return (
    <Card className="border-border/50 bg-card/50 backdrop-blur-sm">
      <CardHeader className="pb-3">
        <CardTitle className="text-base font-semibold">Priority Tasks</CardTitle>
      </CardHeader>
      <CardContent className="space-y-2">
        {tasks.map((task) => (
          <div
            key={task.id}
            className="flex items-center gap-3 rounded-lg border border-border/40 px-3 py-2.5 transition-colors hover:bg-muted/50"
          >
            <div
              className={cn(
                "h-2 w-2 shrink-0 rounded-full",
                task.priority === "highest" && "bg-red-500",
                task.priority === "high" && "bg-orange-500",
                task.priority === "medium" && "bg-amber-500",
                task.priority === "low" && "bg-zinc-400",
              )}
            />
            <span className="flex-1 truncate text-sm">{task.title}</span>
            <span className="shrink-0 text-xs capitalize text-muted-foreground">
              {task.status.replace("_", " ")}
            </span>
          </div>
        ))}
      </CardContent>
    </Card>
  );
}
