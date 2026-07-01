import {
  clearTokens,
  getAccessToken,
  getRefreshToken,
  isAuthenticated,
  setTokens,
} from "@/lib/auth";

describe("auth token helpers", () => {
  beforeEach(() => {
    clearTokens();
  });

  it("stores and retrieves access and refresh tokens", () => {
    setTokens("access-abc", "refresh-xyz");
    expect(getAccessToken()).toBe("access-abc");
    expect(getRefreshToken()).toBe("refresh-xyz");
    expect(isAuthenticated()).toBe(true);
  });

  it("clears tokens on logout", () => {
    setTokens("access-abc", "refresh-xyz");
    clearTokens();
    expect(getAccessToken()).toBeNull();
    expect(getRefreshToken()).toBeNull();
    expect(isAuthenticated()).toBe(false);
  });

  it("reports unauthenticated when no access token", () => {
    expect(isAuthenticated()).toBe(false);
  });
});
