import { Button } from "@/components/ui/button";

export function Pagination({ page, pageCount, onPageChange }) {
  return (
    <div className="ui-pagination">
      <Button type="button" variant="ghost" size="sm" onClick={() => onPageChange(Math.max(1, page - 1))} disabled={page === 1}>
        Previous
      </Button>
      <span>
        Page {page} of {pageCount}
      </span>
      <Button type="button" variant="ghost" size="sm" onClick={() => onPageChange(Math.min(pageCount, page + 1))} disabled={page === pageCount}>
        Next
      </Button>
    </div>
  );
}
