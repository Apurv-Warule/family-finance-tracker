import { createAuthClient } from "@neon/auth";
import { BetterAuthReactAdapter } from "@neon/auth/react/adapters";

const authUrl = (import.meta as ImportMeta & { env: { VITE_NEON_AUTH_URL?: string } }).env.VITE_NEON_AUTH_URL;

if (!authUrl) {
  throw new Error("FinNest authentication is not configured. Set VITE_NEON_AUTH_URL.");
}

export const authClient = createAuthClient(authUrl, {
  adapter: BetterAuthReactAdapter(),
});
