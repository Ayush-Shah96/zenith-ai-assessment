import { useEffect, useState } from "react";
import {
    CheckCircle2,
    FileText,
    Upload,
    XCircle,
} from "lucide-react";

import api from "../api/client";
import { me } from "../api/auth";
import SectionHeader from "../components/SectionHeader";


const ACCEPTED_TYPES =
    ".pdf,.txt,.md,.csv,.docx";


export default function KnowledgePage() {
    const [user, setUser] =
        useState(null);

    const [documents, setDocuments] =
        useState([]);

    const [file, setFile] =
        useState(null);

    const [title, setTitle] =
        useState("");

    const [category, setCategory] =
        useState("General");

    const [version, setVersion] =
        useState("1.0");

    const [loading, setLoading] =
        useState(false);

    const [message, setMessage] =
        useState("");

    useEffect(() => {
        me()
            .then(setUser)
            .catch(() => { });

        loadDocuments();
    }, []);


    async function loadDocuments() {
        try {
            const { data } =
                await api.get(
                    "/knowledge/"
                );

            setDocuments(data);
        } catch (error) {
            setMessage(
                error?.response?.data
                    ?.detail ||
                "Could not load knowledge documents."
            );
        }
    }


    async function uploadDocument(
        event
    ) {
        event.preventDefault();

        if (!file) {
            setMessage(
                "Please select a document."
            );
            return;
        }

        setLoading(true);
        setMessage("");

        const formData =
            new FormData();

        formData.append(
            "file",
            file
        );

        formData.append(
            "title",
            title || file.name
        );

        formData.append(
            "category",
            category
        );

        formData.append(
            "version",
            version
        );

        try {
            await api.post(
                "/knowledge/",
                formData,
                {
                    headers: {
                        "Content-Type":
                            "multipart/form-data",
                    },
                }
            );

            setMessage(
                "Document uploaded and indexed successfully."
            );

            setFile(null);
            setTitle("");

            await loadDocuments();
        } catch (error) {
            setMessage(
                error?.response?.data
                    ?.detail ||
                "Document ingestion failed."
            );
        } finally {
            setLoading(false);
        }
    }


    async function publishDocument(
        id
    ) {
        try {
            await api.post(
                `/knowledge/${id}/publish/`
            );

            await loadDocuments();
        } catch (error) {
            setMessage(
                error?.response?.data
                    ?.detail ||
                "Could not publish document."
            );
        }
    }


    async function unpublishDocument(
        id
    ) {
        try {
            await api.post(
                `/knowledge/${id}/unpublish/`
            );

            await loadDocuments();
        } catch (error) {
            setMessage(
                error?.response?.data
                    ?.detail ||
                "Could not unpublish document."
            );
        }
    }


    async function deleteDocument(
        id
    ) {
        if (
            !window.confirm(
                "Delete this document?"
            )
        ) {
            return;
        }

        try {
            await api.delete(
                `/knowledge/${id}/`
            );

            await loadDocuments();
        } catch (error) {
            setMessage(
                error?.response?.data
                    ?.detail ||
                "Could not delete document."
            );
        }
    }


    if (
        user &&
        user.role !== "ADMIN"
    ) {
        return (
            <div>
                <SectionHeader
                    title="Knowledge Center"
                    description="Approved internal documents available to Zenith AI."
                />

                <div className="rounded-2xl border border-red-200 bg-red-50 p-6 text-sm text-red-700">
                    Admin access is required to ingest and manage knowledge documents.
                </div>
            </div>
        );
    }


    return (
        <div>

            <SectionHeader
                title="Knowledge Center"
                description="Upload approved company documents and make them available to Zenith AI."
            />


            {message && (
                <div className="mb-5 rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm shadow-soft">
                    {message}
                </div>
            )}


            <div className="grid gap-6 xl:grid-cols-[380px_1fr]">

                <form
                    onSubmit={uploadDocument}
                    className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft"
                >

                    <div className="flex items-center gap-3">
                        <div className="grid h-10 w-10 place-items-center rounded-xl bg-slate-950 text-white">
                            <Upload size={18} />
                        </div>

                        <div>
                            <div className="font-semibold">
                                Ingest document
                            </div>

                            <div className="text-xs text-slate-400">
                                Admin only
                            </div>
                        </div>
                    </div>


                    <label className="mt-6 block text-sm font-medium">
                        File
                    </label>

                    <input
                        type="file"
                        accept={ACCEPTED_TYPES}
                        onChange={(event) =>
                            setFile(
                                event.target.files?.[0] ||
                                null
                            )
                        }
                        className="mt-2 w-full rounded-xl border border-slate-200 p-3 text-sm"
                    />

                    <div className="mt-2 text-xs text-slate-400">
                        PDF, TXT, Markdown, CSV and DOCX up to 25 MB.
                    </div>


                    <label className="mt-5 block text-sm font-medium">
                        Title
                    </label>

                    <input
                        value={title}
                        onChange={(event) =>
                            setTitle(
                                event.target.value
                            )
                        }
                        placeholder={
                            file?.name ||
                            "Document title"
                        }
                        className="mt-2 w-full rounded-xl border border-slate-200 px-4 py-3 text-sm outline-none focus:border-slate-400"
                    />


                    <label className="mt-4 block text-sm font-medium">
                        Category
                    </label>

                    <input
                        value={category}
                        onChange={(event) =>
                            setCategory(
                                event.target.value
                            )
                        }
                        className="mt-2 w-full rounded-xl border border-slate-200 px-4 py-3 text-sm outline-none focus:border-slate-400"
                    />


                    <label className="mt-4 block text-sm font-medium">
                        Version
                    </label>

                    <input
                        value={version}
                        onChange={(event) =>
                            setVersion(
                                event.target.value
                            )
                        }
                        className="mt-2 w-full rounded-xl border border-slate-200 px-4 py-3 text-sm outline-none focus:border-slate-400"
                    />


                    <button
                        disabled={
                            loading ||
                            !file
                        }
                        className="mt-6 w-full rounded-xl bg-slate-950 px-4 py-3 text-sm font-medium text-white disabled:opacity-40"
                    >
                        {loading
                            ? "Ingesting..."
                            : "Upload and ingest"}
                    </button>

                </form>


                <section className="rounded-2xl border border-slate-200 bg-white shadow-soft">

                    <div className="border-b border-slate-100 p-5">
                        <h2 className="font-semibold">
                            Documents
                        </h2>

                        <p className="mt-1 text-sm text-slate-500">
                            Only published documents are used by Zenith AI's knowledge retrieval layer.
                        </p>
                    </div>


                    <div className="divide-y divide-slate-100">

                        {documents.length === 0 && (
                            <div className="p-10 text-center text-sm text-slate-400">
                                No documents uploaded yet.
                            </div>
                        )}


                        {documents.map(
                            (document) => (
                                <div
                                    key={document.id}
                                    className="p-5"
                                >

                                    <div className="flex flex-col justify-between gap-4 md:flex-row md:items-start">

                                        <div className="flex gap-3">
                                            <div className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-slate-100">
                                                <FileText size={18} />
                                            </div>

                                            <div>
                                                <div className="font-medium">
                                                    {document.title}
                                                </div>

                                                <div className="mt-1 text-xs text-slate-400">
                                                    {document.category}
                                                    {" · "}
                                                    v{document.version}
                                                    {" · "}
                                                    {Math.round(
                                                        document.file_size /
                                                        1024
                                                    )} KB
                                                </div>
                                            </div>
                                        </div>


                                        <div className="flex items-center gap-2">

                                            <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs">
                                                {document.status}
                                            </span>

                                            {document.status ===
                                                "PUBLISHED" ? (
                                                <button
                                                    onClick={() =>
                                                        unpublishDocument(
                                                            document.id
                                                        )
                                                    }
                                                    className="rounded-xl border border-slate-200 px-3 py-2 text-xs"
                                                >
                                                    Unpublish
                                                </button>
                                            ) : (
                                                <button
                                                    onClick={() =>
                                                        publishDocument(
                                                            document.id
                                                        )
                                                    }
                                                    disabled={
                                                        !document.extracted_text
                                                    }
                                                    className="rounded-xl bg-slate-950 px-3 py-2 text-xs text-white disabled:opacity-40"
                                                >
                                                    Publish
                                                </button>
                                            )}

                                            <button
                                                onClick={() =>
                                                    deleteDocument(
                                                        document.id
                                                    )
                                                }
                                                className="rounded-xl p-2 text-red-500 hover:bg-red-50"
                                            >
                                                <XCircle
                                                    size={17}
                                                />
                                            </button>

                                        </div>

                                    </div>


                                    {document.processing_error && (
                                        <div className="mt-4 rounded-xl bg-red-50 p-3 text-xs text-red-700">
                                            {document.processing_error}
                                        </div>
                                    )}


                                    {document.status ===
                                        "PUBLISHED" && (
                                            <div className="mt-4 flex items-center gap-2 text-xs text-emerald-600">
                                                <CheckCircle2
                                                    size={14}
                                                />
                                                Available to Zenith AI
                                            </div>
                                        )}

                                </div>
                            )
                        )}

                    </div>
                </section>

            </div>
        </div>
    );
}