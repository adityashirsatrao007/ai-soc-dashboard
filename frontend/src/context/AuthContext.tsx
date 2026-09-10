import { createContext, useContext, useState, useEffect, useCallback, ReactNode } from 'react';
import { api } from '@/utils/api';
import type { User } from '@/types';

interface AuthContextType {
  user: User | null;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
  isAuthenticated: boolean;
  loading: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const handleLogout = useCallback(() => {
    api.logout();
    setUser(null);
  }, []);

  useEffect(() => {
    api.setOnUnauthorized(handleLogout);

    const validateToken = async () => {
      const token = localStorage.getItem('soc_token');
      if (!token) {
        setLoading(false);
        return;
      }

      api.setToken(token);
      try {
        const userData = await api.getMe();
        setUser(userData);
      } catch {
        api.setToken(null);
      } finally {
        setLoading(false);
      }
    };

    validateToken();
  }, [handleLogout]);

  const login = async (username: string, password: string) => {
    const data = await api.login(username, password);
    setUser(data.user);
  };

  const logout = () => {
    handleLogout();
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, isAuthenticated: !!user, loading }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be used within AuthProvider');
  return context;
}
