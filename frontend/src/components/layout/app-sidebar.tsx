"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Archive,
  Inbox,
  Kanban,
  LayoutDashboard,
  Layers,
  Settings,
  Sparkles,
  Zap,
} from "lucide-react";

import { cn } from "@/lib/utils";

const mainNav = [
  { href: "/overview", label: "Overview", icon: LayoutDashboard },
  { href: "/board", label: "Board", icon: Kanban },
  { href: "/backlog", label: "Backlog", icon: Archive },
  { href: "/projects", label: "Projects", icon: Layers },
  { href: "/inbox", label: "Inbox", icon: Inbox },
];

const secondaryNav = [
  { href: "/settings", label: "Settings", icon: Settings },
];

interface AppSidebarProps {
  onNavigate?: () => void;
}

export function AppSidebar({ onNavigate }: AppSidebarProps) {
  const pathname = usePathname();

  return (
    <aside className="flex h-full w-[240px] flex-col border-r border-sidebar-border bg-sidebar">
      <div className="flex h-14 items-center gap-2.5 border-b border-sidebar-border px-4">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary shadow-lg shadow-primary/25">
          <Zap className="h-4 w-4 text-primary-foreground" />
        </div>
        <div>
          <p className="text-sm font-semibold tracking-tight">IssueFlow</p>
          <p className="text-[10px] text-muted-foreground">AI Project Management</p>
        </div>
      </div>

      <nav className="flex-1 space-y-1 p-3">
        <p className="mb-2 px-2 text-[10px] font-semibold uppercase tracking-widest text-muted-foreground">
          Workspace
        </p>
        {mainNav.map((item) => {
          const isActive = pathname === item.href;
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              onClick={onNavigate}
              className={cn(
                "flex items-center gap-2.5 rounded-lg px-2.5 py-2 text-sm font-medium transition-colors",
                isActive
                  ? "bg-sidebar-accent text-sidebar-accent-foreground"
                  : "text-sidebar-foreground/70 hover:bg-sidebar-accent/50 hover:text-sidebar-foreground",
              )}
            >
              <Icon className={cn("h-4 w-4", isActive && "text-primary")} />
              {item.label}
            </Link>
          );
        })}

        <div className="my-4 border-t border-sidebar-border" />

        <p className="mb-2 px-2 text-[10px] font-semibold uppercase tracking-widest text-muted-foreground">
          AI Tools
        </p>
        <button
          type="button"
          className="flex w-full items-center gap-2.5 rounded-lg px-2.5 py-2 text-sm font-medium text-sidebar-foreground/70 transition-colors hover:bg-sidebar-accent/50 hover:text-sidebar-foreground"
        >
          <Sparkles className="h-4 w-4 text-primary" />
          Task Generator
        </button>

        <div className="my-4 border-t border-sidebar-border" />

        {secondaryNav.map((item) => {
          const isActive = pathname === item.href;
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              onClick={onNavigate}
              className={cn(
                "flex items-center gap-2.5 rounded-lg px-2.5 py-2 text-sm font-medium transition-colors",
                isActive
                  ? "bg-sidebar-accent text-sidebar-accent-foreground"
                  : "text-sidebar-foreground/70 hover:bg-sidebar-accent/50 hover:text-sidebar-foreground",
              )}
            >
              <Icon className="h-4 w-4" />
              {item.label}
            </Link>
          );
        })}
      </nav>

      <div className="border-t border-sidebar-border p-3">
        <div className="rounded-lg bg-primary/10 p-3">
          <p className="text-xs font-medium text-primary">Pro tip</p>
          <p className="mt-1 text-[11px] leading-relaxed text-muted-foreground">
            Press <kbd className="rounded border px-1 font-mono text-[10px]">⌘K</kbd> to search tasks
          </p>
        </div>
      </div>
    </aside>
  );
}
