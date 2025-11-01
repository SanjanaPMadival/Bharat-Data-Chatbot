import { useState } from "react";
import { motion } from "framer-motion";
import { useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Navbar } from "@/components/Navbar";
import { Footer } from "@/components/Footer";
import { toast } from "sonner";
import { Database } from "lucide-react";
import axios from "axios";

// Define the base URL for your FastAPI backend
const API_BASE_URL = "http://localhost:8000";

const Auth = () => {
  const navigate = useNavigate();
  const [isLoading, setIsLoading] = useState(false);

  const [loginData, setLoginData] = useState({
    email: "",
    password: "",
  });

  const [registerData, setRegisterData] = useState({
    name: "", // Changed from fullName to match backend 'name'
    email: "",
    password: "",
    state: "", // Added state, as it's in your UserCreate model
  });

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      // --- FIX: Actual API call ---
      const response = await axios.post(
        `${API_BASE_URL}/api/auth/login`,
        loginData
      );

      // Store user details (including password for subsequent queries)
      localStorage.setItem(
        "bharatdata_user",
        JSON.stringify({
          email: response.data.email,
          name: response.data.name,
          password: loginData.password, // Store password as required by /api/query
        })
      );
      // --- END FIX ---

      toast.success(response.data.message || "Login successful! Welcome back.");
      navigate("/chat");

    } catch (error: any) {
      const detail = error.response?.data?.detail || "Login failed. Please check your credentials.";
      toast.error(detail);
      console.error("Login error:", error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      // --- FIX: Actual API call ---
      // Note: The backend expects 'name', not 'fullName'
      const response = await axios.post(
        `${API_BASE_URL}/api/auth/register`, 
        registerData
      );
      
      // Store user details (including password for subsequent queries)
      localStorage.setItem(
        "bharatdata_user",
        JSON.stringify({
          email: response.data.email,
          name: response.data.name,
          password: registerData.password, // Store password as required by /api/query
        })
      );
      // --- END FIX ---
      
      toast.success("Registration successful! Welcome to BharatData Connect.");
      navigate("/chat");

    } catch (error: any) {
      const errorMessage = error.response?.data?.detail
        ? typeof error.response.data.detail === 'string'
          ? error.response.data.detail
          : Array.isArray(error.response.data.detail)
            ? error.response.data.detail.map((err: any) => err.msg).join(', ')
            : 'Registration failed. Please try again.'
        : 'Registration failed. Please try again.';
      
      toast.error(errorMessage);
      console.error("Registration error:", error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col gradient-subtle">
      <Navbar />

      <div className="flex-1 flex items-center justify-center p-4">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="w-full max-w-md"
        >
          <div className="text-center mb-8">
            <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-primary mb-4">
              <Database className="h-8 w-8 text-primary-foreground" />
            </div>
            <h1 className="text-3xl font-bold mb-2">Welcome Back</h1>
            <p className="text-muted-foreground">
              Access your BharatData Connect account
            </p>
          </div>

          <div className="bg-card rounded-2xl shadow-card p-8 border">
            <Tabs defaultValue="login" className="w-full">
              <TabsList className="grid w-full grid-cols-2 mb-6">
                <TabsTrigger value="login">Login</TabsTrigger>
                <TabsTrigger value="register">Register</TabsTrigger>
              </TabsList>

              <TabsContent value="login">
                <motion.form
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ duration: 0.3 }}
                  onSubmit={handleLogin}
                  className="space-y-4"
                >
                  <div className="space-y-2">
                    <Label htmlFor="login-email">Email</Label>
                    <Input
                      id="login-email"
                      type="email"
                      placeholder="your@email.com"
                      value={loginData.email}
                      onChange={(e) =>
                        setLoginData({ ...loginData, email: e.target.value })
                      }
                      required
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="login-password">Password</Label>
                    <Input
                      id="login-password"
                      type="password"
                      placeholder="••••••••"
                      value={loginData.password}
                      onChange={(e) =>
                        setLoginData({ ...loginData, password: e.target.value })
                      }
                      required
                    />
                  </div>
                  <Button
                    type="submit"
                    className="w-full"
                    disabled={isLoading}
                  >
                    {isLoading ? "Logging in..." : "Login"}
                  </Button>
                </motion.form>
              </TabsContent>

              <TabsContent value="register">
                <motion.form
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ duration: 0.3 }}
                  onSubmit={handleRegister}
                  className="space-y-4"
                >
                  <div className="space-y-2">
                    <Label htmlFor="register-name">Full Name</Label>
                    <Input
                      id="register-name"
                      type="text"
                      placeholder="John Doe"
                      value={registerData.name} // Changed to 'name'
                      onChange={(e) =>
                        setRegisterData({ ...registerData, name: e.target.value })
                      }
                      required
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="register-email">Email</Label>
                    <Input
                      id="register-email"
                      type="email"
                      placeholder="your@email.com"
                      value={registerData.email}
                      onChange={(e) =>
                        setRegisterData({ ...registerData, email: e.target.value })
                      }
                      required
                    />
                  </div>
                   <div className="space-y-2">
                    <Label htmlFor="register-state">State (Optional)</Label>
                    <Input
                      id="register-state"
                      type="text"
                      placeholder="e.g., Karnataka"
                      value={registerData.state}
                      onChange={(e) =>
                        setRegisterData({ ...registerData, state: e.target.value })
                      }
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="register-password">Password</Label>
                    <Input
                      id="register-password"
                      type="password"
                      placeholder="••••••••"
                      value={registerData.password}
                      onChange={(e) =>
                        setRegisterData({ ...registerData, password: e.target.value })
                      }
                      required
                    />
                  </div>
                  <Button
                    type="submit"
                    className="w-full"
                    disabled={isLoading}
                  >
                    {isLoading ? "Creating account..." : "Register"}
                  </Button>
                </motion.form>
              </TabsContent>
            </Tabs>
          </div>
        </motion.div>
      </div>

      <Footer />
    </div>
  );
};

export default Auth;