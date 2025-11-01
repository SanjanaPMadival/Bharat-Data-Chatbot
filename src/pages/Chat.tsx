import { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Navbar } from "@/components/Navbar";
import { Send, Bot, User } from "lucide-react";
import { toast } from "sonner";
import axios from "axios";

// Define the base URL for your FastAPI backend
const API_BASE_URL = "http://localhost:8000";

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: Date;
}

interface StoredUser {
  email: string;
  name: string;
  password?: string; // Password is required by your /query endpoint
}

const Chat = () => {
  const navigate = useNavigate();
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const [user, setUser] = useState<StoredUser | null>(null);

  const suggestedPrompts = [
    "What was the average rainfall in my state last year?",
    "Show me the top 3 crops produced in West Bengal in 2020",
    "How does rainfall affect crop production?",
    "Compare rainfall in 2021 vs 2022 for Maharashtra",
  ];

  useEffect(() => {
    const storedUser = localStorage.getItem("bharatdata_user");
    if (!storedUser) {
      toast.error("Please login to access the chat");
      navigate("/login");
    } else {
      const parsedUser: StoredUser = JSON.parse(storedUser);
      // Check if password exists, as required by the backend
      if (!parsedUser.password) {
        toast.error("Your session is invalid. Please login again.");
        localStorage.removeItem("bharatdata_user");
        navigate("/login");
      }
      setUser(parsedUser);
    }
  }, [navigate]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSendMessage = async (messageText?: string) => {
    const textToSend = messageText || input;
    if (!textToSend.trim() || isLoading || !user) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: "user",
      content: textToSend,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setIsLoading(true);

    try {
      // --- FIX: Actual API call ---
      // Retrieve auth details from state (which came from local storage)
      
      // --- SYNTAX FIX ---
      // Removed the stray underscore after the closing brace
      const { email, password } = user;
      // --- END FIX ---

      if (!email || !password) {
         toast.error("Authentication details missing. Please login again.");
         navigate("/login");
         return;
      }
      
      const response = await axios.post(`${API_BASE_URL}/api/query/query`, {
        message: textToSend,
        email: email,
        password: password, // Sending password as required by backend
      });

      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: response.data.answer, // Use real answer from backend
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, aiMessage]);
    } catch (error: any) {
      const detail = error.response?.data?.detail || "Failed to get response. Please try again.";
      toast.error(detail);
      console.error("Chat error:", error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <div className="min-h-screen flex flex-col bg-muted/30">
      <Navbar />

      <div className="flex-1 container max-w-6xl py-6 flex flex-col gap-4">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center"
        >
          <h1 className="text-2xl md:text-3xl font-bold mb-2">
            Ask BharatData — Your AI-Powered Knowledge Assistant 🇮🇳
          </h1>
          <p className="text-muted-foreground">
            Get instant insights from India's comprehensive data ecosystem
          </p>
        </motion.div>

        {/* Chat Area */}
        <div className="flex-1 bg-card rounded-2xl shadow-card border overflow-hidden flex flex-col">
          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-4 md:p-6 space-y-4">
            {messages.length === 0 ? (
              <motion.div
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                className="flex flex-col items-center justify-center h-full space-y-6 text-center p-8"
              >
                <div className="rounded-full bg-primary/10 p-6">
                  <Bot className="h-12 w-12 text-primary" />
                </div>
                <div className="space-y-2">
                  <h3 className="text-xl font-semibold">Start a conversation</h3>
                  <p className="text-muted-foreground max-w-md">
                    Ask me anything about Indian agriculture and climate data.
                  </p>
                </div>
                <div className="flex flex-wrap gap-2 justify-center">
                  {suggestedPrompts.map((prompt) => (
                    <Button
                      key={prompt}
                      variant="outline"
                      size="sm"
                      onClick={() => handleSendMessage(prompt)}
                      className="text-xs"
                    >
                      {prompt}
                    </Button>
                  ))}
                </div>
              </motion.div>
            ) : (
              <AnimatePresence>
                {messages.map((message, index) => (
                  <motion.div
                    key={message.id}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.3 }}
                    className={`flex gap-3 ${
                      message.role === "user" ? "justify-end" : "justify-start"
                    }`}
                  >
                    {message.role === "assistant" && (
                      <div className="rounded-full bg-primary/10 p-2 h-fit">
                        <Bot className="h-5 w-5 text-primary" />
                      </div>
                    )}
                    <div
                      className={`rounded-2xl px-4 py-3 max-w-[80%] ${
                        message.role === "user"
                          ? "bg-primary text-primary-foreground"
                          : "bg-muted"
                      }`}
                    >
                      <TypewriterText
                        text={message.content}
                        isNew={index === messages.length - 1 && message.role === "assistant"}
                      />
                    </div>
                    {message.role === "user" && (
                      <div className="rounded-full bg-accent/10 p-2 h-fit">
                        <User className="h-5 w-5 text-accent" />
                      </div>
                    )}
                  </motion.div>
                ))}
              </AnimatePresence>
            )}

            {isLoading && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="flex gap-3"
              >
                <div className="rounded-full bg-primary/10 p-2 h-fit">
                  <Bot className="h-5 w-5 text-primary" />
                </div>
                <div className="rounded-2xl px-4 py-3 bg-muted">
                  <div className="flex gap-1">
                    <div className="w-2 h-2 bg-primary/60 rounded-full animate-bounce" />
                    <div className="w-2 h-2 bg-primary/60 rounded-full animate-bounce" style={{ animationDelay: "0.1s" }} />
                    <div className="w-2 h-2 bg-primary/60 rounded-full animate-bounce" style={{ animationDelay: "0.2s" }} />
                  </div>
                </div>
              </motion.div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Input Area */}
          <div className="border-t p-4">
            <div className="flex gap-2">
              <Input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Ask about Indian agriculture and climate..."
                disabled={isLoading}
                className="flex-1"
              />
              <Button
                onClick={() => handleSendMessage()}
                disabled={isLoading || !input.trim()}
                size="icon"
                className="shrink-0"
              >
                <Send className="h-4 w-4" />
              </Button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

import MessageContent from "@/components/MessageContent";

// Typewriter effect component
const TypewriterText = ({ text, isNew }: { text: string; isNew: boolean }) => {
  const [displayedText, setDisplayedText] = useState(isNew ? "" : text);

  useEffect(() => {
    if (!isNew) {
      setDisplayedText(text);
      return;
    }

    let index = 0;
    const timer = setInterval(() => {
      if (index < text.length) {
        setDisplayedText((prev) => text.slice(0, index + 1));
        index++;
      } else {
        clearInterval(timer);
      }
    }, 10); // Shortened delay for a faster feel

    return () => clearInterval(timer);
  }, [text, isNew]);

  return <MessageContent content={displayedText} />;
};

export default Chat;