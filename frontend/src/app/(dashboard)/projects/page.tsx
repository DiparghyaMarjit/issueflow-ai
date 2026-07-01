"use client";

import { FolderKanban, Plus } from "lucide-react";
import { FormEvent, useState } from "react";

import { DashboardHeader } from "@/components/layout/dashboard-header";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { Textarea } from "@/components/ui/textarea";
import {
  useCreateOrganization,
  useCreateProject,
  useOrganizations,
  useProjects,
} from "@/hooks/use-dashboard";

const DEMO_PROJECTS = [
  { id: "1", name: "IssueFlow Platform", key: "IF", description: "Core product development", tasks: 24 },
  { id: "2", name: "Mobile App", key: "MOB", description: "iOS and Android client", tasks: 12 },
  { id: "3", name: "Infrastructure", key: "INF", description: "DevOps and platform engineering", tasks: 8 },
];

function slugify(value: string) {
  return value
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 50);
}

function keyFromName(value: string) {
  const letters = value.replace(/[^a-zA-Z0-9]/g, "").toUpperCase();
  return (letters || "PR").slice(0, 10);
}

export default function ProjectsPage() {
  const [showOrgForm, setShowOrgForm] = useState(false);
  const [showProjectForm, setShowProjectForm] = useState(false);
  const [orgName, setOrgName] = useState("");
  const [orgDescription, setOrgDescription] = useState("");
  const [projectName, setProjectName] = useState("");
  const [projectDescription, setProjectDescription] = useState("");

  const { data: orgs, isLoading: orgsLoading } = useOrganizations();
  const org = orgs?.[0];
  const { data: apiProjects, isLoading: projectsLoading } = useProjects(org?.id);
  const createOrganization = useCreateOrganization();
  const createProject = useCreateProject(org?.id);

  const projects = apiProjects?.length
    ? apiProjects.map((p) => ({
        id: p.id,
        name: p.name,
        key: p.key,
        description: p.description ?? "",
        tasks: 0,
      }))
    : DEMO_PROJECTS;

  const isLoading = orgsLoading || projectsLoading;

  async function handleCreateOrganization(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const name = orgName.trim();
    if (!name) return;

    await createOrganization.mutateAsync({
      name,
      slug: slugify(name),
      description: orgDescription.trim() || undefined,
    });
    setOrgName("");
    setOrgDescription("");
    setShowOrgForm(false);
  }

  async function handleCreateProject(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const name = projectName.trim();
    if (!name || !org) return;

    await createProject.mutateAsync({
      name,
      key: keyFromName(name),
      description: projectDescription.trim() || undefined,
    });
    setProjectName("");
    setProjectDescription("");
    setShowProjectForm(false);
  }

  return (
    <>
      <DashboardHeader title="Projects" description="Manage your team's projects" />
      <main className="space-y-6 p-4 lg:p-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <p className="text-sm text-muted-foreground">
            {org?.name ?? "Create an organization to start using real project data"}
          </p>
          <div className="flex gap-2">
            {!org ? (
              <Button size="sm" className="gap-1.5" onClick={() => setShowOrgForm((v) => !v)}>
                <Plus className="h-4 w-4" />
                New Organization
              </Button>
            ) : (
              <Button size="sm" className="gap-1.5" onClick={() => setShowProjectForm((v) => !v)}>
                <Plus className="h-4 w-4" />
                New Project
              </Button>
            )}
          </div>
        </div>

        {showOrgForm ? (
          <form
            className="grid gap-4 rounded-lg border border-border/60 bg-card/60 p-4 md:grid-cols-[1fr_1fr_auto]"
            onSubmit={handleCreateOrganization}
          >
            <div className="space-y-2">
              <Label htmlFor="org-name">Organization name</Label>
              <Input
                id="org-name"
                value={orgName}
                onChange={(event) => setOrgName(event.target.value)}
                placeholder="Acme Engineering"
                required
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="org-description">Description</Label>
              <Input
                id="org-description"
                value={orgDescription}
                onChange={(event) => setOrgDescription(event.target.value)}
                placeholder="Product and platform work"
              />
            </div>
            <div className="flex items-end">
              <Button type="submit" disabled={createOrganization.isPending || !orgName.trim()}>
                Create
              </Button>
            </div>
          </form>
        ) : null}

        {showProjectForm && org ? (
          <form
            className="grid gap-4 rounded-lg border border-border/60 bg-card/60 p-4 md:grid-cols-[1fr_1fr_auto]"
            onSubmit={handleCreateProject}
          >
            <div className="space-y-2">
              <Label htmlFor="project-name">Project name</Label>
              <Input
                id="project-name"
                value={projectName}
                onChange={(event) => setProjectName(event.target.value)}
                placeholder="IssueFlow Platform"
                required
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="project-description">Description</Label>
              <Textarea
                id="project-description"
                value={projectDescription}
                onChange={(event) => setProjectDescription(event.target.value)}
                placeholder="Core product development"
                className="min-h-9"
              />
            </div>
            <div className="flex items-end">
              <Button type="submit" disabled={createProject.isPending || !projectName.trim()}>
                Create
              </Button>
            </div>
          </form>
        ) : null}

        {isLoading ? (
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
            {Array.from({ length: 3 }).map((_, i) => (
              <Skeleton key={i} className="h-40 rounded-xl" />
            ))}
          </div>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
            {projects.map((project) => (
              <Card
                key={project.id}
                className="group cursor-pointer border-border/50 bg-card/50 transition-all hover:border-primary/30 hover:shadow-lg"
              >
                <CardHeader className="pb-3">
                  <div className="flex items-start justify-between">
                    <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
                      <FolderKanban className="h-5 w-5 text-primary" />
                    </div>
                    <Badge variant="outline" className="font-mono text-xs">
                      {project.key}
                    </Badge>
                  </div>
                  <CardTitle className="mt-3 text-base">{project.name}</CardTitle>
                  <CardDescription className="line-clamp-2">
                    {project.description || "No description"}
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <p className="text-xs text-muted-foreground">
                    {project.tasks > 0 ? `${project.tasks} active tasks` : "Open board"}
                  </p>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </main>
    </>
  );
}
