import { motion } from "framer-motion";

export const Footer = () => {
  return (
    <motion.footer
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.5, delay: 0.2 }}
      className="border-t bg-muted/30 py-6 mt-auto"
    >
      <div className="container text-center text-sm text-muted-foreground">
        <p>© BharatData Connect 2025 | All Rights Reserved</p>
      </div>
    </motion.footer>
  );
};
