"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { authStore } from "@/lib/auth";

export default function Protected({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    const token = authStore.getAccessToken();
    if (!token) {
      router.replace("/login");
      return;
    }
    setIsReady(true);
  }, [router]);

  if (!isReady) {
    return <div className="p-8">Loading...</div>;
  }

  return <>{children}</>;
}
