import { PageHeader } from "@/components/layout/page-header";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { FileText, Upload } from "lucide-react";

export default function KnowledgePage() {
  return (
    <div>
      <PageHeader
        title="Knowledge Base"
        description="Manage documents that power AI responses"
        action={
          <Button size="sm">
            <Upload size={16} className="mr-1.5" />
            Upload Document
          </Button>
        }
      />

      {/* Empty state */}
      <Card className="mt-4">
        <div className="py-16 flex flex-col items-center justify-center text-center">
          <FileText className="text-text-muted mb-3" size={40} strokeWidth={1.5} />
          <p className="text-sm font-medium text-text-primary">No documents yet</p>
          <p className="text-sm text-text-muted mt-1 max-w-xs">
            Upload PDFs or text files to build your knowledge base. The AI will use them to answer customer questions.
          </p>
          <Button variant="secondary" size="sm" className="mt-4">
            <Upload size={14} className="mr-1.5" />
            Upload your first document
          </Button>
        </div>
      </Card>
    </div>
  );
}
