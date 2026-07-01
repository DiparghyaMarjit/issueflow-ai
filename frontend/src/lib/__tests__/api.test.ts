import { authApi, projectsApi, tasksApi } from "@/lib/api";
import { api } from "@/lib/axios";

jest.mock("@/lib/axios", () => ({
  api: {
    get: jest.fn(),
    post: jest.fn(),
    patch: jest.fn(),
    delete: jest.fn(),
  },
}));

const mockedApi = api as jest.Mocked<typeof api>;

describe("API client modules", () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  describe("authApi", () => {
    it("calls register endpoint with payload", async () => {
      mockedApi.post.mockResolvedValue({ data: { id: "1", email: "a@b.com" } });
      await authApi.register({ email: "a@b.com", full_name: "Alice", password: "pass" });
      expect(mockedApi.post).toHaveBeenCalledWith("/auth/register", {
        email: "a@b.com",
        full_name: "Alice",
        password: "pass",
      });
    });

    it("calls login endpoint", async () => {
      mockedApi.post.mockResolvedValue({
        data: { access_token: "a", refresh_token: "r" },
      });
      await authApi.login({ email: "a@b.com", password: "pass" });
      expect(mockedApi.post).toHaveBeenCalledWith("/auth/login", {
        email: "a@b.com",
        password: "pass",
      });
    });

    it("calls me endpoint", async () => {
      mockedApi.get.mockResolvedValue({ data: { id: "1" } });
      await authApi.me();
      expect(mockedApi.get).toHaveBeenCalledWith("/auth/me");
    });
  });

  describe("projectsApi", () => {
    it("lists projects for organization", async () => {
      mockedApi.get.mockResolvedValue({ data: [] });
      await projectsApi.list("org-1");
      expect(mockedApi.get).toHaveBeenCalledWith("/organizations/org-1/projects");
    });

    it("creates project", async () => {
      mockedApi.post.mockResolvedValue({ data: { id: "p1" } });
      await projectsApi.create("org-1", { name: "App", key: "APP" });
      expect(mockedApi.post).toHaveBeenCalledWith("/organizations/org-1/projects", {
        name: "App",
        key: "APP",
      });
    });
  });

  describe("tasksApi", () => {
    it("creates task under project", async () => {
      mockedApi.post.mockResolvedValue({ data: { id: "t1" } });
      await tasksApi.create("proj-1", { title: "Fix bug", priority: "high" });
      expect(mockedApi.post).toHaveBeenCalledWith("/projects/proj-1/tasks", {
        title: "Fix bug",
        priority: "high",
      });
    });
  });
});
