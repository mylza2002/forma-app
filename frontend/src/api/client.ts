import { z } from "zod";
import type { components, paths } from "./schema";
type Problem = components["schemas"]["Problem"];
type Health = components["schemas"]["Health"];
const health: z.ZodType<Health> = z.object({ status: z.literal("ok") });
const problem = z.object({
  code: z.string().regex(/^[a-z_]+$/),
  request_id: z.uuid(),
});
export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: Problem["code"],
    readonly requestId?: string,
  ) {
    super("No se pudo completar la solicitud.");
  }
}
export async function get<T>(
  path: keyof paths,
  schema: z.ZodType<T>,
  signal?: AbortSignal,
) {
  const response = await fetch(path, {
    signal,
    credentials: "same-origin",
    cache: "no-store",
    headers: { Accept: "application/json" },
  });
  const requestId = z
    .uuid()
    .safeParse(response.headers.get("X-Request-ID")).data;
  const body: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const issue = problem.safeParse(body).data;
    throw new ApiError(
      response.status,
      issue?.code ?? "http_error",
      requestId ?? issue?.request_id,
    );
  }
  const parsed = schema.safeParse(body);
  if (!parsed.success)
    throw new ApiError(response.status, "invalid_response", requestId);
  return { data: parsed.data, requestId };
}
export const readiness = (signal?: AbortSignal) =>
  get("/api/v1/health/ready/", health, signal);
