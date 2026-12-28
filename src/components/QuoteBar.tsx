import { useEffect, useState } from "react";

async function fetchQuoteText(): Promise<string> {
  const quotesBase =
    process.env.NEXT_PUBLIC_QUOTES_API_URL ?? "http://localhost:3001";
  const url = `${quotesBase.replace(/\/$/, "")}/quote`;
  const response = await fetch(url);
  const data = (await response.json()) as { quote: string };
  return data.quote;
}

export const QuoteBar = () => {
  const [quote, setQuote] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const getQuote = async () => {
    setLoading(true);
    setError(null);
    try {
      setQuote(await fetchQuoteText());
    } catch {
      setError("Failed to fetch quote");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let active = true;
    fetchQuoteText()
      .then((nextQuote) => {
        if (active) {
          setQuote(nextQuote);
        }
      })
      .catch(() => {
        if (active) {
          setError("Failed to fetch quote");
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="w-full bg-neutral-300">
      <div className="mx-auto flex w-full max-w-7xl items-center justify-between px-4 py-4 sm:px-6 lg:px-8">
        <div className="italic">{loading ? "Loading..." : error || quote}</div>
        <button
          onClick={() => void getQuote()}
          className="rounded-md bg-neutral-100 px-2 py-1 text-sm hover:bg-neutral-500 hover:text-neutral-100"
        >
          Get a new quote
        </button>
      </div>
    </div>
  );
};

export default QuoteBar;
