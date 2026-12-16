import { beforeEach, describe, expect, it, vi } from "vitest";

const { post } = vi.hoisted(() => ({ post: vi.fn() }));

vi.mock("../lib/api", () => ({ api: { post } }));

import { useAuthStore } from "./authStore";
import type { User } from "../types";

const user = {
  id: "user-1",
  email: "agent@example.com",
  full_name: "Agent Example",
  role: "agent",
  organization_id: "org-1",
} as User;

describe("authentication store", () => {
  beforeEach(() => {
    localStorage.clear();
    post.mockReset();
    useAuthStore.setState({ user: null, accessToken: null, refreshTokenValue: null });
  });

  it("stores a successful login while excluding the refresh token from persistence", async () => {
    post.mockResolvedValueOnce({
      data: { user, access_token: "access-1", refresh_token: "refresh-1" },
    });

    await expect(useAuthStore.getState().login(user.email, "correct-password")).resolves.toBeNull();

    expect(post).toHaveBeenCalledWith("/auth/login", {
      email: user.email,
      password: "correct-password",
    });
    expect(useAuthStore.getState()).toMatchObject({
      user,
      accessToken: "access-1",
      refreshTokenValue: "refresh-1",
    });
    const persisted = JSON.parse(localStorage.getItem("cf-auth") ?? "{}");
    expect(persisted.state).toMatchObject({ user, accessToken: "access-1", refreshTokenValue: null });
  });

  it("returns a two-factor challenge without marking the user authenticated", async () => {
    post.mockResolvedValueOnce({
      data: { token_type: "challenge", challenge_token: "challenge-1", methods: ["totp"] },
    });

    await expect(useAuthStore.getState().login(user.email, "correct-password")).resolves.toEqual({
      challenge_token: "challenge-1",
      methods: ["totp"],
    });
    expect(useAuthStore.getState().user).toBeNull();
    expect(useAuthStore.getState().accessToken).toBeNull();
  });

  it("clears local authentication when server logout fails", async () => {
    useAuthStore.setState({ user, accessToken: "access-1", refreshTokenValue: "refresh-1" });
    post.mockRejectedValueOnce(new Error("network unavailable"));

    await useAuthStore.getState().logout();

    expect(post).toHaveBeenCalledWith("/auth/logout", { token: "access-1" });
    expect(useAuthStore.getState()).toMatchObject({
      user: null,
      accessToken: null,
      refreshTokenValue: null,
    });
  });
});
