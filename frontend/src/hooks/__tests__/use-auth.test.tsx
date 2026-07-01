import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderHook, waitFor } from "@testing-library/react";
import type { ReactNode } from "react";

import { useCurrentUser } from "@/hooks/use-auth";
import { authApi } from "@/lib/api";
import { setTokens } from "@/lib/auth";

jest.mock("@/lib/api", () => ({
  authApi: {
    me: jest.fn(),
    login: jest.fn(),
    register: jest.fn(),
    logout: jest.fn(),
  },
}));

const mockedAuthApi = authApi as jest.Mocked<typeof authApi>;

function createWrapper() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return function Wrapper({ children }: { children: ReactNode }) {
    return <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>;
  };
}

describe("useCurrentUser", () => {
  beforeEach(() => {
    localStorage.clear();
    jest.clearAllMocks();
  });

  it("fetches current user when authenticated", async () => {
    setTokens("token", "refresh");
    mockedAuthApi.me.mockResolvedValue({
      data: { id: "1", email: "user@test.com", full_name: "User", role: "user" },
    } as never);

    const { result } = renderHook(() => useCurrentUser(), { wrapper: createWrapper() });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));
    expect(result.current.data?.email).toBe("user@test.com");
  });

  it("does not fetch when unauthenticated", () => {
    renderHook(() => useCurrentUser(), { wrapper: createWrapper() });
    expect(mockedAuthApi.me).not.toHaveBeenCalled();
  });
});
