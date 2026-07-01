import { api } from "@/lib/axios";
import type {
  Organization,
  PaginatedResponse,
  Project,
  RegisterResponse,
  Task,
  TokenPair,
  User,
} from "@/types/api";

export const authApi = {
  register: (data: { email: string; full_name: string; password: string }) =>
    api.post<RegisterResponse>("/auth/register", data),
  login: (data: { email: string; password: string }) => api.post<TokenPair>("/auth/login", data),
  logout: (refresh_token: string) => api.post<{ message: string }>("/auth/logout", { refresh_token }),
  refresh: (refresh_token: string) => api.post<TokenPair>("/auth/refresh", { refresh_token }),
  me: () => api.get<User>("/auth/me"),
  forgotPassword: (data: { email: string }) =>
    api.post<{ message: string }>("/auth/forgot-password", data),
  resetPassword: (data: { token: string; new_password: string }) =>
    api.post<{ message: string }>("/auth/reset-password", data),
  verifyEmail: (data: { token: string }) =>
    api.post<{ message: string }>("/auth/verify-email", data),
  resendVerification: (data: { email: string }) =>
    api.post<{ message: string }>("/auth/resend-verification", data),
};

export const organizationsApi = {
  list: () => api.get<Organization[]>("/organizations"),
  get: (id: string) => api.get<Organization>(`/organizations/${id}`),
  create: (data: { name: string; slug: string; description?: string }) =>
    api.post<Organization>("/organizations", data),
};

export const projectsApi = {
  list: (orgId: string) => api.get<Project[]>(`/organizations/${orgId}/projects`),
  get: (id: string) => api.get<Project>(`/projects/${id}`),
  create: (orgId: string, data: { name: string; key: string; description?: string }) =>
    api.post<Project>(`/organizations/${orgId}/projects`, data),
};

export const tasksApi = {
  list: (projectId: string, params?: { status?: string; offset?: number; limit?: number }) =>
    api.get<PaginatedResponse<Task>>(`/projects/${projectId}/tasks`, { params }),
  get: (id: string) => api.get<Task>(`/tasks/${id}`),
  create: (
    projectId: string,
    data: {
      title: string;
      description?: string;
      task_type?: string;
      priority?: string;
      assignee_id?: string;
    },
  ) => api.post<Task>(`/projects/${projectId}/tasks`, data),
  update: (id: string, data: Record<string, unknown>) => api.patch<Task>(`/tasks/${id}`, data),
};

export const notificationsApi = {
  unreadCount: () => api.get<{ count: number }>("/notifications/unread-count"),
};
