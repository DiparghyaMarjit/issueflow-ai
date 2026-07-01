"use client";

import { useMemo } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { notificationsApi, organizationsApi, projectsApi, tasksApi } from "@/lib/api";
import { isAuthenticated } from "@/lib/auth";
import type { TaskStatus } from "@/types/api";

export function useOrganizations() {
  return useQuery({
    queryKey: ["organizations"],
    queryFn: async () => {
      const { data } = await organizationsApi.list();
      return data;
    },
    enabled: isAuthenticated(),
  });
}

export function useProjects(organizationId: string | undefined) {
  return useQuery({
    queryKey: ["projects", organizationId],
    queryFn: async () => {
      const { data } = await projectsApi.list(organizationId!);
      return data;
    },
    enabled: Boolean(organizationId) && isAuthenticated(),
  });
}

export function useTasks(projectId: string | undefined) {
  return useQuery({
    queryKey: ["tasks", projectId],
    queryFn: async () => {
      const { data } = await tasksApi.list(projectId!, { limit: 100 });
      return data.items;
    },
    enabled: Boolean(projectId) && isAuthenticated(),
  });
}

export function useWorkspaceSelection() {
  const organizations = useOrganizations();
  const organization = organizations.data?.[0];
  const projects = useProjects(organization?.id);
  const project = projects.data?.[0];

  return useMemo(
    () => ({
      organization,
      organizations: organizations.data ?? [],
      project,
      projects: projects.data ?? [],
      isLoading: organizations.isLoading || projects.isLoading,
      hasWorkspace: Boolean(organization),
      hasProject: Boolean(project),
    }),
    [
      organization,
      organizations.data,
      organizations.isLoading,
      project,
      projects.data,
      projects.isLoading,
    ],
  );
}

export function useCreateOrganization() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (data: { name: string; slug: string; description?: string }) => {
      const response = await organizationsApi.create(data);
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["organizations"] });
    },
  });
}

export function useCreateProject(organizationId: string | undefined) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (data: { name: string; key: string; description?: string }) => {
      if (!organizationId) {
        throw new Error("Create an organization before adding a project.");
      }

      const response = await projectsApi.create(organizationId, data);
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["projects", organizationId] });
    },
  });
}

export function useCreateTask(projectId: string | undefined) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (data: {
      title: string;
      description?: string;
      task_type?: string;
      priority?: string;
      status?: TaskStatus;
    }) => {
      if (!projectId) {
        throw new Error("Create a project before adding tasks.");
      }

      const { status, ...createData } = data;
      const response = await tasksApi.create(projectId, createData);

      if (status && response.data.status !== status) {
        const updated = await tasksApi.update(response.data.id, { status });
        return updated.data;
      }

      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["tasks", projectId] });
    },
  });
}

export function useUpdateTaskStatus(projectId: string | undefined) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({ taskId, status }: { taskId: string; status: TaskStatus }) => {
      const response = await tasksApi.update(taskId, { status });
      return response.data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["tasks", projectId] });
    },
  });
}

export function useUnreadNotifications() {
  return useQuery({
    queryKey: ["notifications", "unread-count"],
    queryFn: async () => {
      const { data } = await notificationsApi.unreadCount();
      return data.count;
    },
    enabled: isAuthenticated(),
    refetchInterval: 60_000,
  });
}
