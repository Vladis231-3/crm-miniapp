import { useRef, useState } from "react";
import { Navbar } from "./components/Navbar";
import { Hero } from "./components/Hero";
import { Services } from "./components/Services";
import type { ServiceTitle } from "./components/Services";
import { Pricing } from "./components/Pricing";
import { Testimonials } from "./components/Testimonials";
import { Contact } from "./components/Contact";
import { Footer } from "./components/Footer";
import { useContent } from "./useContent";

export default function App() {
  const { content, loading } = useContent();
  const [selectedService, setSelectedService] = useState<ServiceTitle | "">("");
  const contactRef = useRef<HTMLElement>(null);

  const handleBook = (service: ServiceTitle) => {
    setSelectedService(service);
    setTimeout(() => {
      contactRef.current?.scrollIntoView({ behavior: "smooth" });
    }, 50);
  };

  return (
    <div className="min-h-screen">
      <Navbar />
      <main>
        <Hero />
        <Services onBook={handleBook} apiServices={content?.services ?? []} loading={loading} />
        <Pricing services={content?.services ?? []} loading={loading} />
        <Testimonials />
        <Contact ref={contactRef} preselectedService={selectedService} />
      </main>
      <Footer />
    </div>
  );
}
