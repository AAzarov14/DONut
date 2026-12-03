import { HTTPError } from "ky";

export const inputCls =
  "w-full p-2 rounded-xl border border-fg bg-bg text-text placeholder:text-fg/60";

export const submitCls =
  "p-2 rounded-xl bg-text text-bg cursor-pointer disabled:opacity-50";

export function getAuthErrorMessage(error: unknown): string {
  if (!error) return "";
  if (error instanceof HTTPError) {
    if (error.response.status === 401) return "Неверный логин или пароль";
    if (error.response.status === 409) return "Пользователь уже существует";
    return "Ошибка сервера";
  }
  return "Нет соединения с сервером";
}

export interface AuthResponse {
  access_token: string;
}