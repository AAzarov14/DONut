import { useState, type SubmitEvent } from "react";
import { Link, useNavigate } from "react-router";
import { useMutation } from "@tanstack/react-query";
import { apiV1 } from "@/lib/api";
import { getAuthErrorMessage, inputCls, submitCls, type AuthResponse } from "./shared";

const LoginPage = () => {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const { mutate, isPending, error } = useMutation({
    mutationFn: (data: { email: string; password: string }) =>
      apiV1.post("auth/login", { json: data }).json<AuthResponse>(),
    onSuccess: ({ access_token }) => {
      localStorage.setItem("token", access_token);
      navigate("/orders");
    },
  });

  const submit = (e: SubmitEvent) => {
    e.preventDefault();
    mutate({ email, password });
  };

  const message = getAuthErrorMessage(error);

  return (
    <div className="max-w-100 mx-auto p-3 pt-12">
      <h1 className="font-norilsk text-3xl mb-6">Вход</h1>
      <form onSubmit={submit} className="flex flex-col gap-4">
        <label className="flex flex-col gap-1">
          Email
          <input
            type="email"
            required
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className={inputCls}
            placeholder="your@company.ru"
          />
        </label>
        <label className="flex flex-col gap-1">
          Пароль
          <input
            type="password"
            required
            minLength={6}
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className={inputCls}
            placeholder="******"
          />
        </label>
        {message && <span className="text-accent">{message}</span>}
        <button type="submit" disabled={isPending} className={submitCls}>
          {isPending ? "Входим..." : "Войти"}
        </button>
      </form>
      <span className="block mt-4">
        Нет аккаунта?{" "}
        <Link to="/register" className="text-accent underline">
          Зарегистрироваться
        </Link>
      </span>
    </div>
  );
};

export default LoginPage;