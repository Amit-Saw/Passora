import { QueryClient } from "@tanstack/react-query";

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: (failureCount, error) => {
        const status =
          error instanceof Error && "status" in error
            ? Number(error.status)
            : undefined;

        return (
          failureCount < 2 &&
          status !== 401 &&
          status !== 403 &&
          status !== 404 &&
          status !== 422
        );
      },
      refetchOnWindowFocus: false,
    },
    mutations: {
      retry: false,
    },
  },
});
