"use client";

import { Bell } from "lucide-react";

import { DashboardHeader } from "@/components/layout/dashboard-header";
import { Card, CardContent } from "@/components/ui/card";
import { formatRelativeTime } from "@/lib/utils";

const DEMO_NOTIFICATIONS = [
  {
    id: "1",
    title: "Task assigned to you",
    body: "You were assigned to: Implement OAuth2 authentication flow",
    is_read: false,
    created_at: new Date(Date.now() - 3600000).toISOString(),
  },
  {
    id: "2",
    title: "New comment on your task",
    body: "Sam Rivera commented on Fix pagination on task list API",
    is_read: false,
    created_at: new Date(Date.now() - 7200000).toISOString(),
  },
  {
    id: "3",
    title: "Task status changed",
    body: "Sprint retrospective summary moved to Done",
    is_read: true,
    created_at: new Date(Date.now() - 86400000).toISOString(),
  },
];

export default function InboxPage() {
  return (
    <>
      <DashboardHeader title="Inbox" description="Notifications and updates" />
      <main className="mx-auto max-w-2xl p-4 lg:p-6">
        <div className="space-y-2">
          {DEMO_NOTIFICATIONS.map((notification) => (
            <Card
              key={notification.id}
              className={`cursor-pointer border-border/50 transition-colors hover:bg-muted/30 ${
                !notification.is_read ? "bg-primary/5 border-primary/20" : "bg-card/50"
              }`}
            >
              <CardContent className="flex gap-3 p-4">
                <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-primary/10">
                  <Bell className="h-4 w-4 text-primary" />
                </div>
                <div className="min-w-0 flex-1">
                  <div className="flex items-start justify-between gap-2">
                    <p className="text-sm font-medium">{notification.title}</p>
                    {!notification.is_read ? (
                      <span className="mt-1.5 h-2 w-2 shrink-0 rounded-full bg-primary" />
                    ) : null}
                  </div>
                  <p className="mt-0.5 text-sm text-muted-foreground">{notification.body}</p>
                  <p className="mt-1.5 text-xs text-muted-foreground">
                    {formatRelativeTime(notification.created_at)}
                  </p>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </main>
    </>
  );
}
