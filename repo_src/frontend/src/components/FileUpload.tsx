import { useState, useRef } from 'react';
import { ingestFile, ingestBatch } from '../services/api';

interface FileUploadProps {
  onComplete?: () => void;
}

export function FileUpload({ onComplete }: FileUploadProps) {
  const [files, setFiles] = useState<File[]>([]);
  const [sourceType, setSourceType] = useState('note');
  const [isUploading, setIsUploading] = useState(false);
  const [results, setResults] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      const selectedFiles = Array.from(e.target.files);
      setFiles(selectedFiles);
      setError(null);
      setResults(null);
    }
  };

  const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    const droppedFiles = Array.from(e.dataTransfer.files).filter(
      (file) => file.type === 'text/plain' || file.name.match(/\.(txt|md|markdown)$/i)
    );

    if (droppedFiles.length === 0) {
      setError('Please drop only text files (.txt, .md)');
      return;
    }

    setFiles(droppedFiles);
    setError(null);
    setResults(null);
  };

  const handleDragOver = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
  };

  const handleUpload = async () => {
    if (files.length === 0) {
      setError('Please select at least one file');
      return;
    }

    setIsUploading(true);
    setError(null);
    setResults(null);

    try {
      if (files.length === 1) {
        // Single file upload
        const result = await ingestFile(files[0], sourceType);
        setResults({
          type: 'single',
          data: result,
        });
      } else {
        // Batch upload
        const result = await ingestBatch(files, sourceType);
        setResults({
          type: 'batch',
          data: result,
        });
      }

      // Clear files after successful upload
      setFiles([]);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }

      // Call completion callback if provided
      if (onComplete) {
        onComplete();
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to upload files');
    } finally {
      setIsUploading(false);
    }
  };

  const removeFile = (index: number) => {
    setFiles(files.filter((_, i) => i !== index));
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h2 className="text-2xl font-bold mb-4">Upload Files</h2>
      <p className="text-gray-600 mb-4">
        Upload .txt or .md files to automatically extract people and interactions.
      </p>

      <div className="space-y-4">
        {/* Source Type Selector */}
        <div>
          <label htmlFor="file-source-type" className="block text-sm font-medium text-gray-700 mb-1">
            Source Type
          </label>
          <select
            id="file-source-type"
            value={sourceType}
            onChange={(e) => setSourceType(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="note">Note</option>
            <option value="transcript">Transcript</option>
            <option value="message">Message</option>
            <option value="email">Email</option>
            <option value="meeting">Meeting</option>
            <option value="document">Document</option>
          </select>
        </div>

        {/* Drop Zone */}
        <div
          onDrop={handleDrop}
          onDragOver={handleDragOver}
          className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:border-blue-500 transition-colors cursor-pointer"
          onClick={() => fileInputRef.current?.click()}
        >
          <div className="space-y-2">
            <svg
              className="mx-auto h-12 w-12 text-gray-400"
              stroke="currentColor"
              fill="none"
              viewBox="0 0 48 48"
            >
              <path
                d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02"
                strokeWidth={2}
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
            <p className="text-gray-600">
              <span className="font-medium text-blue-600">Click to upload</span> or drag and drop
            </p>
            <p className="text-sm text-gray-500">Text files only (.txt, .md)</p>
          </div>
          <input
            ref={fileInputRef}
            type="file"
            multiple
            accept=".txt,.md,.markdown"
            onChange={handleFileSelect}
            className="hidden"
          />
        </div>

        {/* Selected Files */}
        {files.length > 0 && (
          <div className="space-y-2">
            <p className="text-sm font-medium text-gray-700">
              Selected Files ({files.length}):
            </p>
            <div className="space-y-1">
              {files.map((file, index) => (
                <div
                  key={index}
                  className="flex items-center justify-between bg-gray-50 p-2 rounded"
                >
                  <div className="flex items-center space-x-2">
                    <svg
                      className="h-5 w-5 text-gray-400"
                      fill="currentColor"
                      viewBox="0 0 20 20"
                    >
                      <path
                        fillRule="evenodd"
                        d="M4 4a2 2 0 012-2h4.586A2 2 0 0112 2.586L15.414 6A2 2 0 0116 7.414V16a2 2 0 01-2 2H6a2 2 0 01-2-2V4z"
                        clipRule="evenodd"
                      />
                    </svg>
                    <span className="text-sm text-gray-700">{file.name}</span>
                    <span className="text-xs text-gray-500">
                      ({(file.size / 1024).toFixed(1)} KB)
                    </span>
                  </div>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      removeFile(index);
                    }}
                    className="text-red-600 hover:text-red-800 text-sm"
                  >
                    Remove
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Upload Button */}
        <button
          onClick={handleUpload}
          disabled={isUploading || files.length === 0}
          className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
        >
          {isUploading ? 'Uploading...' : `Upload ${files.length} File${files.length !== 1 ? 's' : ''}`}
        </button>
      </div>

      {/* Error Message */}
      {error && (
        <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-md">
          <p className="text-red-800 text-sm">{error}</p>
        </div>
      )}

      {/* Results */}
      {results && (
        <div className="mt-4 p-4 bg-green-50 border border-green-200 rounded-md">
          <h3 className="font-semibold text-green-900 mb-2">✓ Upload Complete</h3>
          {results.type === 'single' ? (
            <div className="text-sm text-green-800 space-y-1">
              <p>• Found {results.data.entities_found} entities</p>
              <p>• Created {results.data.people_created} new people</p>
              <p>• Updated {results.data.people_updated} existing people</p>
              <p>• Recorded {results.data.interactions_created} interactions</p>
            </div>
          ) : (
            <div className="text-sm text-green-800 space-y-1">
              <p>• Processed {results.data.total_texts_processed} files</p>
              <p>• Found {results.data.total_entities_found} entities</p>
              <p>• Created {results.data.total_people_created} new people</p>
              <p>• Updated {results.data.total_people_updated} existing people</p>
              <p>• Recorded {results.data.total_interactions_created} interactions</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
