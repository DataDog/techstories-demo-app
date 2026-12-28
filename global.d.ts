import "@testing-library/jest-dom";
import type React from "react";

declare global {
  namespace JSX {
    type Element = React.JSX.Element;
    // eslint-disable-next-line @typescript-eslint/no-empty-object-type
    interface IntrinsicElements extends React.JSX.IntrinsicElements {}
  }
}

export {};
