import { PrismaClient } from "~/generated/prisma/client";
import { createPrismaPgAdapter } from "~/server/prisma-adapter";

export function createTestPrismaClient() {
  const connectionString =
    process.env.DATABASE_URL ??
    "postgresql://user:password@127.0.0.1:5432/db?schema=techstories";
  return new PrismaClient({
    adapter: createPrismaPgAdapter(connectionString),
  });
}
