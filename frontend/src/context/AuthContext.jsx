import { createContext, useContext, useState } from "react";
import { loginUser, registerUser, logoutUser, getStoredUser } from "../services/authService";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(getStoredUser());

  const login = async (credentials) => {
    const u = await loginUser(credentials);
    setUser(u);
    return u;
  };

  const register = async (data) => {
    const u = await registerUser(data);
    setUser(u);
    return u;
  };

  const logout = () => {
    logoutUser();
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
