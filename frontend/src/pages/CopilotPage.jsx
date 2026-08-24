import { useRef, useState } from "react";
import {
  Image as ImageIcon,
  Mic,
  Paperclip,
  Send,
  Sparkles,
  Square,
  Volume2,
  X,
} from "lucide-react";

import api from "../api/client";
import SectionHeader from "../components/SectionHeader";


export default function CopilotPage() {
  const [message, setMessage] = useState("");

  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text:
        "I’m Zenith AI. Ask about products, approved pricing, inventory, customers, or uploaded company documents.",
    },
  ]);

  const [loading, setLoading] = useState(false);

  const [selectedImage, setSelectedImage] = useState(null);
  const [imagePreview, setImagePreview] = useState(null);

  const [voiceListening, setVoiceListening] = useState(false);

  const recognitionRef = useRef(null);
  const fileInputRef = useRef(null);


  /*
   * Send a normal typed message.
   *
   * IMPORTANT:
   * This function NEVER speaks the response automatically.
   */
  async function sendMessage(customMessage = null) {
    const value = (
      customMessage ?? message
    ).trim();

    if (!value || loading) {
      return;
    }

    setMessages((current) => [
      ...current,
      {
        role: "user",
        text: value,
        inputMode: customMessage !== null
          ? "voice"
          : "text",
      },
    ]);

    if (customMessage === null) {
      setMessage("");
    }

    setLoading(true);

    try {
      const { data } = await api.post(
        "/ai/chat/",
        {
          message: value,
        }
      );

      const assistantMessage = {
        role: "assistant",
        text:
          data.answer ||
          data.detail ||
          "No grounded response was available.",
        sources: data.sources || [],
        meta: data.tool_events || [],
      };

      setMessages((current) => [
        ...current,
        assistantMessage,
      ]);

    } catch (error) {
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          text:
            error?.response?.data?.detail ||
            "The AI service is currently unavailable.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  }


  /*
   * Voice-specific send.
   *
   * This is the ONLY automatic path that speaks the response.
   */
  async function sendVoiceMessage(
    voiceText
  ) {
    const value = (
      voiceText || ""
    ).trim();

    if (!value || loading) {
      return;
    }

    setMessages((current) => [
      ...current,
      {
        role: "user",
        text: value,
        inputMode: "voice",
      },
    ]);

    setMessage("");

    setLoading(true);

    try {
      const { data } = await api.post(
        "/ai/chat/",
        {
          message: value,
        }
      );

      const responseText =
        data.answer ||
        data.detail ||
        "No grounded response was available.";

      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          text: responseText,
          sources: data.sources || [],
          meta: data.tool_events || [],
        },
      ]);

      /*
       * Voice responses are spoken ONLY because the user
       * explicitly initiated this request through the microphone.
       */
      speak(responseText);

    } catch (error) {
      const errorText =
        error?.response?.data?.detail ||
        "The AI service is currently unavailable.";

      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          text: errorText,
        },
      ]);

      /*
       * We deliberately do not speak errors automatically.
       */
    } finally {
      setLoading(false);
    }
  }


  async function analyzeImage() {
    if (!selectedImage || loading) {
      return;
    }

    const formData = new FormData();

    formData.append(
      "file",
      selectedImage
    );

    setMessages((current) => [
      ...current,
      {
        role: "user",
        text:
          `Analyze image: ${selectedImage.name}`,
        inputMode: "image",
      },
    ]);

    setLoading(true);

    try {
      const { data } = await api.post(
        "/ai/analyze-image/",
        formData,
        {
          headers: {
            "Content-Type":
              "multipart/form-data",
          },
        }
      );

      const text =
        data.text ||
        data.answer ||
        "Image analysis completed.";

      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          text,
          meta: [
            {
              name: "vision",
              status: "success",
            },
          ],
        },
      ]);

      /*
       * IMPORTANT:
       * Image analysis does NOT automatically trigger speech.
       */
    } catch (error) {
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          text:
            error?.response?.data?.detail ||
            "Image analysis failed.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  }


  function handleImageSelected(event) {
    const file =
      event.target.files?.[0];

    if (!file) {
      return;
    }

    setSelectedImage(file);

    const url =
      URL.createObjectURL(file);

    setImagePreview(url);
  }


  function clearImage() {
    setSelectedImage(null);

    if (imagePreview) {
      URL.revokeObjectURL(
        imagePreview
      );
    }

    setImagePreview(null);

    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  }


  /*
   * Start browser microphone recognition.
   *
   * The response is not sent until speech recognition finishes.
   * Once finished, the transcript is routed through the voice-specific
   * path which is allowed to speak the answer.
   */
  function startVoiceInput() {
    if (
      !(
        "SpeechRecognition" in window ||
        "webkitSpeechRecognition" in window
      )
    ) {
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          text:
            "Voice input is not supported by this browser. Please use Chrome or another browser with Web Speech support.",
        },
      ]);

      return;
    }

    const SpeechRecognition =
      window.SpeechRecognition ||
      window.webkitSpeechRecognition;

    const recognition =
      new SpeechRecognition();

    recognition.continuous = false;
    recognition.interimResults = true;
    recognition.lang = "en-IN";

    recognition.onstart = () => {
      setVoiceListening(true);
    };

    recognition.onresult = (event) => {
      let transcript = "";

      for (
        let index = event.resultIndex;
        index < event.results.length;
        index += 1
      ) {
        transcript +=
          event.results[index][0]
            .transcript;
      }

      setMessage(
        transcript
      );
    };

    recognition.onerror = () => {
      setVoiceListening(false);
    };

    recognition.onend = () => {
      setVoiceListening(false);
    };

    recognitionRef.current =
      recognition;

    recognition.start();
  }


  /*
   * When the microphone stops, submit the captured transcript
   * through the voice path.
   */
  function stopVoiceInput() {
    const recognition =
      recognitionRef.current;

    if (!recognition) {
      setVoiceListening(false);
      return;
    }

    /*
     * Read the latest transcript from the current input state.
     *
     * React state updates can be asynchronous, so a tiny deferred
     * submission gives the final recognition result time to populate.
     */
    recognition.stop();

    setVoiceListening(false);

    setTimeout(() => {
      setMessage((currentMessage) => {
        const transcript =
          currentMessage.trim();

        if (transcript) {
          sendVoiceMessage(
            transcript
          );
        }

        return "";
      });
    }, 150);
  }


  /*
   * Read aloud is always a manual action.
   */
  function speak(text) {
    if (
      !(
        "speechSynthesis" in window
      )
    ) {
      return;
    }

    if (!text?.trim()) {
      return;
    }

    window.speechSynthesis.cancel();

    const utterance =
      new SpeechSynthesisUtterance(
        text
      );

    utterance.lang = "en-IN";
    utterance.rate = 1;
    utterance.pitch = 1;

    window.speechSynthesis.speak(
      utterance
    );
  }


  return (
    <div>
      <SectionHeader
        title="AI Copilot"
        description="Text, voice, image analysis, business tools, and approved company knowledge in one workspace."
      />

      <div className="grid gap-6 xl:grid-cols-[1fr_320px]">

        <section className="flex min-h-[680px] flex-col rounded-2xl border border-slate-200 bg-white shadow-soft">

          <div className="flex items-center gap-3 border-b border-slate-100 p-4">

            <div className="grid h-10 w-10 place-items-center rounded-xl bg-slate-950 text-white">
              <Sparkles size={18} />
            </div>

            <div>
              <div className="font-medium">
                Zenith AI
              </div>

              <div className="text-xs text-slate-400">
                Grounded sales copilot
              </div>
            </div>

          </div>


          <div className="flex-1 space-y-4 overflow-y-auto p-4 md:p-6">

            {messages.map(
              (item, index) => (
                <div
                  key={index}
                  className={`flex ${item.role === "user"
                    ? "justify-end"
                    : "justify-start"
                    }`}
                >

                  <div
                    className={`max-w-3xl rounded-2xl px-4 py-3 text-sm leading-6 ${item.role === "user"
                      ? "bg-slate-950 text-white"
                      : "bg-slate-50 text-slate-700"
                      }`}
                  >

                    <div className="whitespace-pre-wrap">
                      {item.text}
                    </div>


                    {item.meta?.length ? (
                      <div className="mt-3 border-t border-slate-200 pt-2 text-xs text-slate-500">
                        {item.meta.map(
                          (event, eventIndex) => (
                            <div
                              key={
                                eventIndex
                              }
                            >
                              {event.name}:{" "}
                              {
                                event.status
                              }
                            </div>
                          )
                        )}
                      </div>
                    ) : null}


                    {item.sources?.length ? (
                      <div className="mt-4 border-t border-slate-200 pt-3">

                        <div className="text-xs font-semibold uppercase tracking-wide text-slate-400">
                          Sources
                        </div>

                        <div className="mt-2 space-y-2">

                          {item.sources.map(
                            (source) => (
                              <div
                                key={
                                  source.document_id
                                }
                                className="rounded-lg bg-white p-2 text-xs text-slate-600"
                              >
                                <div className="font-medium">
                                  {source.title}
                                </div>

                                <div className="mt-1 text-slate-400">
                                  Version{" "}
                                  {source.version}
                                </div>
                              </div>
                            )
                          )}

                        </div>
                      </div>
                    ) : null}


                    {item.role ===
                      "assistant" && (
                        <button
                          onClick={() =>
                            speak(
                              item.text
                            )
                          }
                          className="mt-3 flex items-center gap-1 text-xs text-slate-400 hover:text-slate-700"
                        >
                          <Volume2
                            size={13}
                          />
                          Read aloud
                        </button>
                      )}

                  </div>

                </div>
              )
            )}


            {loading && (
              <div className="text-sm text-slate-400">
                Zenith AI is processing…
              </div>
            )}

          </div>


          {imagePreview && (
            <div className="border-t border-slate-100 px-4 pt-3">

              <div className="relative inline-block overflow-hidden rounded-xl border border-slate-200">

                <img
                  src={imagePreview}
                  alt="Selected"
                  className="max-h-40 max-w-xs object-contain"
                />

                <button
                  onClick={clearImage}
                  className="absolute right-2 top-2 grid h-7 w-7 place-items-center rounded-full bg-slate-950/80 text-white"
                >
                  <X size={14} />
                </button>

              </div>


              <div className="mt-2 flex gap-2">

                <button
                  onClick={analyzeImage}
                  disabled={loading}
                  className="rounded-xl bg-slate-950 px-4 py-2 text-sm text-white disabled:opacity-40"
                >
                  Analyze image
                </button>

                <button
                  onClick={clearImage}
                  className="rounded-xl border border-slate-200 px-4 py-2 text-sm"
                >
                  Remove
                </button>

              </div>
            </div>
          )}


          <div className="border-t border-slate-100 p-4">

            <div className="flex items-end gap-2 rounded-2xl border border-slate-200 bg-slate-50 p-2">

              <button
                onClick={() =>
                  fileInputRef.current?.click()
                }
                className="rounded-xl p-2 text-slate-500 hover:bg-white"
                title="Upload image"
              >
                <Paperclip size={18} />
              </button>


              <input
                ref={fileInputRef}
                type="file"
                accept="image/png,image/jpeg,image/webp"
                className="hidden"
                onChange={
                  handleImageSelected
                }
              />


              <textarea
                rows={2}
                value={message}
                onChange={(event) =>
                  setMessage(
                    event.target.value
                  )
                }
                onKeyDown={(event) => {
                  if (
                    event.key === "Enter" &&
                    !event.shiftKey
                  ) {
                    event.preventDefault();

                    sendMessage();
                  }
                }}
                className="max-h-40 flex-1 resize-none bg-transparent px-2 py-2 text-sm outline-none"
                placeholder="Ask about products, price, inventory, customers or company documents…"
              />


              <button
                onClick={
                  voiceListening
                    ? stopVoiceInput
                    : startVoiceInput
                }
                className={`grid h-10 w-10 place-items-center rounded-xl ${voiceListening
                  ? "bg-red-600 text-white"
                  : "text-slate-500 hover:bg-white"
                  }`}
                title={
                  voiceListening
                    ? "Stop recording"
                    : "Voice input"
                }
              >
                {voiceListening ? (
                  <Square size={16} />
                ) : (
                  <Mic size={18} />
                )}
              </button>


              <button
                onClick={() =>
                  sendMessage()
                }
                disabled={loading}
                className="grid h-10 w-10 place-items-center rounded-xl bg-slate-950 text-white disabled:opacity-40"
              >
                <Send size={17} />
              </button>

            </div>


            {voiceListening && (
              <div className="mt-2 flex items-center gap-2 text-xs text-red-600">
                <Mic size={13} />
                Listening…
              </div>
            )}


            <div className="mt-2 text-[11px] text-slate-400">
              Text and image responses stay silent. Voice responses are spoken only when you ask through the microphone.
            </div>

          </div>

        </section>


        <aside className="space-y-4">

          {[
            [
              "Current price",
              "Check an approved price and validity window.",
            ],
            [
              "Inventory check",
              "See warehouse stock from business data.",
            ],
            [
              "Compare products",
              "Bring product specifications together.",
            ],
            [
              "Company knowledge",
              "Ask about approved uploaded documents.",
            ],
          ].map(
            ([title, text]) => (
              <button
                key={title}
                onClick={() => {
                  if (
                    title ===
                    "Current price"
                  ) {
                    setMessage(
                      "What is the current approved price for Acetone?"
                    );
                  } else if (
                    title ===
                    "Inventory check"
                  ) {
                    setMessage(
                      "How much Xylene is available in inventory?"
                    );
                  } else {
                    setMessage(
                      text
                    );
                  }
                }}
                className="w-full rounded-2xl border border-slate-200 bg-white p-4 text-left shadow-soft hover:border-slate-300"
              >
                <div className="font-medium">
                  {title}
                </div>

                <div className="mt-1 text-sm leading-5 text-slate-500">
                  {text}
                </div>
              </button>
            )
          )}

        </aside>

      </div>
    </div>
  );
}