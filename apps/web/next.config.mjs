// Validate before Next.js bundles NEXT_PUBLIC_* values into the browser.
const publishableKey = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;

if (publishableKey && !publishableKey.startsWith("sb_publishable_")) {
  let role;
  try {
    role = JSON.parse(
      Buffer.from(publishableKey.split(".")[1], "base64url").toString("utf8")
    ).role;
  } catch {
    // Only publishable keys and legacy anon JWTs are accepted.
  }
  if (role !== "anon") {
    throw new Error("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY must be a publishable or legacy anon key.");
  }
}

export default {};
