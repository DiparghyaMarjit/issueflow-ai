"use client";

import { useEffect, useRef } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense } from "react";
import { CheckCircle2, XCircle } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useVerifyEmail } from "@/hooks/use-auth";
import { getApiErrorMessage } from "@/lib/axios";

function VerifyEmailContent() {
  const searchParams = useSearchParams();
  const token = searchParams.get("token") ?? "";
  const verifyEmail = useVerifyEmail();
  const { mutate } = verifyEmail;
  const attempted = useRef(false);

  useEffect(() => {
    if (token && !attempted.current) {
      attempted.current = true;
      mutate(token);
    }
  }, [token, mutate]);

  if (!token) {
    return (
      <Card className="border-border/50 bg-card/80 shadow-2xl backdrop-blur-xl">
        <CardContent className="pt-6 text-center">
          <XCircle className="mx-auto h-10 w-10 text-destructive" />
          <p className="mt-4 text-sm text-muted-foreground">Invalid verification link.</p>
        </CardContent>
      </Card>
    );
  }

  if (verifyEmail.isPending) {
    return (
      <Card className="border-border/50 bg-card/80 shadow-2xl backdrop-blur-xl">
        <CardContent className="py-10 text-center">
          <p className="text-sm text-muted-foreground">Verifying your email...</p>
        </CardContent>
      </Card>
    );
  }

  if (verifyEmail.isError) {
    return (
      <Card className="border-border/50 bg-card/80 shadow-2xl backdrop-blur-xl">
        <CardContent className="pt-6 text-center">
          <XCircle className="mx-auto h-10 w-10 text-destructive" />
          <p className="mt-4 text-sm text-destructive">{getApiErrorMessage(verifyEmail.error)}</p>
          <Button variant="outline" className="mt-4" asChild>
            <Link href="/login">Go to sign in</Link>
          </Button>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card className="border-border/50 bg-card/80 shadow-2xl backdrop-blur-xl">
      <CardHeader className="text-center">
        <CheckCircle2 className="mx-auto h-12 w-12 text-emerald-500" />
        <CardTitle className="text-2xl">Email verified</CardTitle>
        <CardDescription>Your account is ready. You can now sign in.</CardDescription>
      </CardHeader>
      <CardContent>
        <Button className="w-full" asChild>
          <Link href="/login">Sign in</Link>
        </Button>
      </CardContent>
    </Card>
  );
}

export default function VerifyEmailPage() {
  return (
    <Suspense fallback={<div className="text-center text-muted-foreground">Loading...</div>}>
      <VerifyEmailContent />
    </Suspense>
  );
}
