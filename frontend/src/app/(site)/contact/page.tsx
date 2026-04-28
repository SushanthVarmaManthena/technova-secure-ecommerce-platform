export const metadata = {
  title: "Contact Us - Technova Electronics",
  description: "Get in touch with us",
};

export default function ContactPage() {
  return (
    <section className="pb-20">
      <div className="container">
        <div className="text-center mb-12">
          <h2 className="font-bold text-3xl md:text-4xl text-dark mb-4">Contact Us</h2>
          <p className="text-dark-4 max-w-xl mx-auto">
            Have questions? We'd love to hear from you.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-4xl mx-auto">
          <div className="bg-white rounded-xl border border-gray-3 p-8">
            <h3 className="font-semibold text-xl text-dark mb-6">Send us a message</h3>
            
            <form className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-dark mb-1">First Name</label>
                  <input type="text" className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-dark mb-1">Last Name</label>
                  <input type="text" className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue" />
                </div>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-dark mb-1">Email</label>
                <input type="email" className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue" />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-dark mb-1">Subject</label>
                <input type="text" className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue" />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-dark mb-1">Message</label>
                <textarea rows={5} className="w-full px-4 py-2 border border-gray-3 rounded-lg focus:outline-none focus:border-blue resize-none"></textarea>
              </div>
              
              <button type="submit" className="w-full py-3 bg-blue text-white font-medium rounded-lg hover:bg-blue-dark transition-colors">
                Send Message
              </button>
            </form>
          </div>
          
          <div className="space-y-6">
            <div className="bg-white rounded-xl border border-gray-3 p-8">
              <h3 className="font-semibold text-xl text-dark mb-4">Contact Information</h3>
              
              <div className="space-y-4">
                <div className="flex items-start gap-4">
                  <div className="w-10 h-10 rounded-full bg-blue/10 flex items-center justify-center flex-shrink-0">
                    <svg className="w-5 h-5 text-blue" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
                    </svg>
                  </div>
                  <div>
                    <h4 className="font-medium text-dark">Address</h4>
                    <p className="text-dark-4 text-sm">123 Commerce Street, New York, NY 10001</p>
                  </div>
                </div>
                
                <div className="flex items-start gap-4">
                  <div className="w-10 h-10 rounded-full bg-blue/10 flex items-center justify-center flex-shrink-0">
                    <svg className="w-5 h-5 text-blue" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                    </svg>
                  </div>
                  <div>
                    <h4 className="font-medium text-dark">Email</h4>
                    <p className="text-dark-4 text-sm">support@technovaelectronics.com</p>
                  </div>
                </div>
                
                <div className="flex items-start gap-4">
                  <div className="w-10 h-10 rounded-full bg-blue/10 flex items-center justify-center flex-shrink-0">
                    <svg className="w-5 h-5 text-blue" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
                    </svg>
                  </div>
                  <div>
                    <h4 className="font-medium text-dark">Phone</h4>
                    <p className="text-dark-4 text-sm">+1 (555) 123-4567</p>
                  </div>
                </div>
              </div>
            </div>
            
            <div className="bg-white rounded-xl border border-gray-3 p-8">
              <h3 className="font-semibold text-xl text-dark mb-4">Business Hours</h3>
              <div className="space-y-2 text-dark-4">
                <p>Monday - Friday: 9:00 AM - 6:00 PM</p>
                <p>Saturday: 10:00 AM - 4:00 PM</p>
                <p>Sunday: Closed</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
