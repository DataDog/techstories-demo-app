import { PrismaPg } from "@prisma/adapter-pg";

export function createPrismaPgAdapter(connectionString: string): PrismaPg {
  const url = new URL(connectionString);
  const schema = url.searchParams.get("schema") ?? "public";
  url.searchParams.delete("schema");

  return new PrismaPg({ connectionString: url.toString() }, { schema });
}
