import { createContext, PropsWithChildren, useContext } from "react";

type AppConfig = {
  apiBaseUrl: string;
};

const AppConfigContext = createContext<AppConfig>({
  apiBaseUrl: import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000",
});

export function AppConfigProvider({ children }: PropsWithChildren) {
  return <AppConfigContext.Provider value={{ apiBaseUrl: import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000" }}>{children}</AppConfigContext.Provider>;
}

export function useAppConfig() {
  return useContext(AppConfigContext);
}
