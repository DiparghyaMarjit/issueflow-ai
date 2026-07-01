import Link from "next/link";
import { ArrowRight, Kanban, Sparkles, Zap } from "lucide-react";

import { ThemeToggle } from "@/components/layout/theme-toggle";
import { Button } from "@/components/ui/button";

export default function LandingPage() {
  return (
    <div className="relative min-h-screen overflow-hidden bg-background">
      <div className="gradient-mesh absolute inset-0" />
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-primary/5 via-background to-background" />

      <header className="relative z-10 flex items-center justify-between px-6 py-5">
        <div className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-primary shadow-lg shadow-primary/30">
            <Zap className="h-5 w-5 text-primary-foreground" />
          </div>
          <span className="text-lg font-semibold tracking-tight">IssueFlow</span>
        </div>
        <div className="flex items-center gap-2">
          <ThemeToggle />
          <Button variant="ghost" asChild>
            <Link href="/login">Sign in</Link>
          </Button>
          <Button asChild>
            <Link href="/register">Get started</Link>
          </Button>
        </div>
      </header>

      <main className="relative z-10 mx-auto max-w-5xl px-6 pb-24 pt-16 text-center">
        <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-primary/20 bg-primary/10 px-4 py-1.5 text-sm text-primary">
          <Sparkles className="h-3.5 w-3.5" />
          AI-powered project management
        </div>

        <h1 className="mx-auto max-w-3xl text-4xl font-bold tracking-tight sm:text-6xl sm:leading-[1.1]">
          Ship faster with{" "}
          <span className="bg-gradient-to-r from-primary to-blue-500 bg-clip-text text-transparent">
            intelligent
          </span>{" "}
          project workflows
        </h1>

        <p className="mx-auto mt-6 max-w-2xl text-lg text-muted-foreground">
          IssueFlow combines the speed of Linear, the clarity of Notion, and the power of Jira —
          enhanced with AI task generation, bug analysis, and sprint summaries.
        </p>

        <div className="mt-10 flex flex-col items-center justify-center gap-3 sm:flex-row">
          <Button size="lg" className="gap-2 px-8" asChild>
            <Link href="/register">
              Start for free
              <ArrowRight className="h-4 w-4" />
            </Link>
          </Button>
          <Button size="lg" variant="outline" className="gap-2" asChild>
            <Link href="/login">
              <Kanban className="h-4 w-4" />
              View demo
            </Link>
          </Button>
        </div>

        <div className="mt-20 grid gap-6 sm:grid-cols-3">
          {[
            {
              title: "Kanban Boards",
              desc: "Visualize workflow with drag-and-drop columns inspired by Jira.",
            },
            {
              title: "AI Task Generator",
              desc: "Turn natural language into structured, prioritized tasks instantly.",
            },
            {
              title: "Team Inbox",
              desc: "Stay on top of assignments, comments, and status changes.",
            },
          ].map((feature) => (
            <div
              key={feature.title}
              className="glass rounded-2xl p-6 text-left transition-transform hover:-translate-y-1"
            >
              <h3 className="font-semibold">{feature.title}</h3>
              <p className="mt-2 text-sm text-muted-foreground">{feature.desc}</p>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}
