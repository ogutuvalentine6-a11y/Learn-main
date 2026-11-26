import React from "react";

type Props = {
  variant?: "header" | "footer";
};

export default function SupportContactLinks({
  variant = "footer",
}: Props) {
  const header = variant === "header";

  return (
    <div
      className={
        header
          ? "flex flex-wrap items-center gap-x-4 gap-y-2 text-xs"
          : "flex flex-wrap items-center gap-x-6 gap-y-3 text-sm"
      }
    >
      <a
        href="tel:0182862949"
        className="inline-flex items-center gap-2 hover:underline transition-colors"
        aria-label="Call Help and Support at 0182862949"
      >
        <span className="font-semibold">Help &amp; Support:</span>
        <span>0182862949</span>
      </a>

      <a
        href="https://wa.me/254751775084"
        target="_blank"
        rel="noopener noreferrer"
        className="inline-flex items-center gap-3 rounded-lg transition-colors hover:text-green-400 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-green-500"
        aria-label="Send feedback to Learn on WhatsApp"
      >
        <svg
          width="32"
          height="32"
          viewBox="0 0 32 32"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
          aria-hidden="true"
          className="shrink-0"
        >
          <circle cx="16" cy="16" r="16" fill="#25D366" />
          <path
            d="M8.2 24.1L9.5 19.8C8.7 18.5 8.3 17 8.3 15.5C8.3 11 11.9 7.4 16.4 7.4C20.9 7.4 24.5 11 24.5 15.5C24.5 20 20.9 23.6 16.4 23.6C15 23.6 13.6 23.2 12.4 22.5L8.2 24.1Z"
            stroke="white"
            strokeWidth="1.7"
            strokeLinejoin="round"
          />
          <path
            d="M13.1 11.9C12.8 11.9 12.5 12.1 12.3 12.4C12 12.7 11.6 13.2 11.6 14.1C11.6 15 12.3 16 12.4 16.2C12.5 16.4 13.8 18.6 15.9 19.5C17.6 20.3 18 20.1 18.4 20.1C18.8 20 19.7 19.7 19.9 19.2C20.1 18.7 20.1 18.3 20 18.2C19.9 18.1 19.7 18 19.4 17.8L18.1 17.2C17.8 17.1 17.6 17.1 17.4 17.4L16.8 18.1C16.6 18.3 16.4 18.3 16.1 18.2C15.7 18 15.1 17.8 14.5 17.2C14 16.7 13.7 16.1 13.6 15.8C13.5 15.5 13.6 15.4 13.8 15.2L14.2 14.7C14.4 14.5 14.4 14.3 14.3 14.1L13.7 12.7C13.5 12.2 13.3 11.9 13.1 11.9Z"
            fill="white"
          />
        </svg>

        <span className="font-semibold">WhatsApp Feedback</span>
      </a>
    </div>
  );
}
