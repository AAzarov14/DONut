import ky from "ky";

export const BACKEND_URL = "http://localhost:8000";

export const api = ky.create({
  baseUrl: BACKEND_URL,
})

export const apiV1 = api.extend({
  prefix: "/api/v1/",
})