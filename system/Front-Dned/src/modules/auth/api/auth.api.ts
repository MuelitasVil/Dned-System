import { organizationalClient } from "../../../clients/organizationalClient";

export type AuthToken = { access_token: string; token_type: "bearer" };
export type AuthMessage = { message: string; email: string };

export async function login(email: string, password: string) {
  const { data } = await organizationalClient.post<AuthToken>("/auth/login", { email, password });
  return data;
}

export async function register(email: string, password: string) {
  const { data } = await organizationalClient.post<AuthMessage>("/auth/register", { email, password });
  return data;
}
