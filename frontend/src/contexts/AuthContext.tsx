import { useCallback, useEffect, useMemo, useState, type ReactNode } from "react";
import { AuthContext } from "@/hooks/useAuth";
import { authService } from "@/services/authService";
import type { User } from "@/utils/types";
import { tokenStorage } from "@/utils/tokenStorage";

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const bootstrap = async () => {
      if (!tokenStorage.getAccessToken()) {
        setIsLoading(false);
        return;
      }

      try {
        const profile = await authService.me();
        setUser(profile);
      } catch {
        tokenStorage.clear();
      } finally {
        setIsLoading(false);
      }
    };

    void bootstrap();
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    await authService.login({ email, password });
    const profile = await authService.me();
    setUser(profile);
  }, []);

  const register = useCallback(async (email: string, password: string, fullName?: string) => {
    await authService.register({ email, password, full_name: fullName });
    await login(email, password);
  }, [login]);

  const logout = useCallback(async () => {
    await authService.logout();
    setUser(null);
  }, []);

  const value = useMemo(
    () => ({ user, isLoading, login, register, logout }),
    [user, isLoading, login, register, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
