import { useState, type SubmitEvent } from "react";
import { Link, useNavigate } from "react-router";
import { useMutation } from "@tanstack/react-query";
import { apiV1 } from "@/lib/api";
import { getAuthErrorMessage, inputCls, submitCls, type AuthResponse } from "./shared";

const RegisterPage = () => {
  const navigate = useNavigate();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const { mutate, isPending, error } = useMutation({
    mutationFn: (data: { name: string; email: string; password: string }) =>
      apiV1.post("auth/register", { json: data }).json<AuthResponse>(),
    onSuccess: ({ access_token }) => {
      localStorage.setItem("token", access_token);
      navigate("/orders");
    },
  });

  const submit = (e: SubmitEvent) => {
    e.preventDefault();
    mutate({ name, email, password });
  };

  const message = getAuthErrorMessage(error);

  return (
    <div className="max-w-100 mx-auto p-3 pt-12">
      <h1 className="font-norilsk text-3xl mb-6">Регистрация</h1>
      <form onSubmit={submit} className="flex flex-col gap-4">
        <label className="flex flex-col gap-1">
          Название компании
          <input
            type="text"
            required
            autoComplete="organization"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className={inputCls}
            placeholder="ООО ПончикОпт"
          />
        </label>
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
            autoComplete="new-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className={inputCls}
            placeholder="******"
          />
        </label>
        {message && <span className="text-accent">{message}</span>}
        <button type="submit" disabled={isPending} className={submitCls}>
          {isPending ? "Создаём..." : "Создать аккаунт"}
        </button>
      </form>
      <span className="block mt-4">
        Уже есть аккаунт?{" "}
        <Link to="/login" className="text-accent underline">
          Войти
        </Link>
      </span>
    </div>
  );
};

export default RegisterPage;