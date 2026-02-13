const TOKEN_KEY = "teamboard_access_token";
const REFRESH_KEY = "teamboard_refresh_token";

export const authStore = {
  setTokens(access: string, refresh: string) {
    localStorage.setItem(TOKEN_KEY, access);
    localStorage.setItem(REFRESH_KEY, refresh);
  },
  getAccessToken(): string | null {
    return typeof window !== "undefined" ? localStorage.getItem(TOKEN_KEY) : null;
  },
  getRefreshToken(): string | null {
    return typeof window !== "undefined" ? localStorage.getItem(REFRESH_KEY) : null;
  },
  clear() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(REFRESH_KEY);
  },
};
