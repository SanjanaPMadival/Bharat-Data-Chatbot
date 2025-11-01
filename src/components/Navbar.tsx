import { Link, useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Database, LogOut } from "lucide-react";
import { motion } from "framer-motion";

export const Navbar = () => {
  const navigate = useNavigate();
  const isLoggedIn = localStorage.getItem("bharatdata_user");

  const handleLogout = () => {
    localStorage.removeItem("bharatdata_user");
    navigate("/");
  };

  return (
    <motion.nav
      initial={{ y: -20, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.5 }}
      className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60"
    >
      <div className="container flex h-16 items-center justify-between">
        <Link to="/" className="flex items-center space-x-2 group">
          <div className="rounded-lg bg-primary p-2 transition-transform group-hover:scale-105">
            <Database className="h-5 w-5 text-primary-foreground" />
          </div>
          <span className="text-xl font-bold bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">
            BharatData Connect
          </span>
        </Link>

        <div className="flex items-center space-x-6">
          <Link
            to="/"
            className="text-sm font-medium text-muted-foreground transition-colors hover:text-primary"
          >
            Home
          </Link>
          <Link
            to="/#about"
            className="text-sm font-medium text-muted-foreground transition-colors hover:text-primary"
          >
            About
          </Link>
          {isLoggedIn ? (
            <>
              <Link
                to="/chat"
                className="text-sm font-medium text-muted-foreground transition-colors hover:text-primary"
              >
                Chat
              </Link>
              <Button
                onClick={handleLogout}
                variant="outline"
                size="sm"
                className="gap-2"
              >
                <LogOut className="h-4 w-4" />
                Logout
              </Button>
            </>
          ) : (
            <Link to="/login">
              <Button variant="default" size="sm">
                Login / Register
              </Button>
            </Link>
          )}
        </div>
      </div>
    </motion.nav>
  );
};
