// * ============================================================
// * API Base Resolver & Safe JSON Parser (Mobile / Android / iOS Ready)
// * Uses Same-Origin ("") on Vercel/Render/custom domains for max speed,
// * zero CORS issues, and full compatibility with mobile networks (no VPN).
// * ============================================================

export function resolveApiBase(): string {
  const configured = process.env.NEXT_PUBLIC_API_URL?.trim().replace(/\/$/, "");
  if (typeof window === "undefined") {
    return configured || "";
  }

  const host = window.location.hostname.toLowerCase();
  if (host === "localhost" || host === "127.0.0.1") {
    return configured || "";
  }

  // Same-origin on Vercel / Render / production domains (proxy handled in next.config.ts if external)
  if (host.endsWith(".onrender.com")) {
    return "";
  }
  if (host.endsWith(".vercel.app")) {
    return configured || "";
  }

  return configured || "";
}

export async function parseJsonSafe<T>(res: Response): Promise<T> {
  const contentType = res.headers.get("content-type") || "";
  const isJson = contentType.toLowerCase().includes("application/json");

  if (!isJson) {
    const rawText = await res.text().catch(() => "");
    const snippet = rawText.trim().slice(0, 140);
    throw new Error(
      !res.ok
        ? `Server returned ${res.status} (non-JSON response). Please retry in a moment.`
        : snippet
        ? `Unexpected non-JSON response from server.`
        : "Empty response from server."
    );
  }

  const data = (await res.json()) as Record<string, unknown>;
  if (!res.ok) {
    const msg =
      (typeof data?.error === "string" && data.error) ||
      (typeof data?.message === "string" && data.message) ||
      `Request failed (${res.status})`;
    throw new Error(msg);
  }

  return data as T;
}
