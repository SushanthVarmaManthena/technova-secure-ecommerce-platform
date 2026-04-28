import apiClient from "@/lib/api-client";

export const authService = {
    login: async (credentials: { email: string; password: string }) => {
        const response = await apiClient.post("/auth/login/", credentials);
        console.log("Login response:", response.data);
        return response.data;
    },
    
    register: async (userData: { 
        email: string; 
        password: string; 
        first_name?: string; 
        last_name?: string;
    }) => {
        const response = await apiClient.post("/auth/register/", userData);
        return response.data;
    },
    
    logout: async () => {
        const response = await apiClient.post("/auth/logout/");
        return response.data;
    },
    
    getCurrentUser: async () => {
        const response = await apiClient.get("/accounts/me/");
        return response.data;
    },
    
    verifyEmail: async (token: string) => {
        const response = await apiClient.post("/auth/verify-email/", { token });
        return response.data;
    },
    
    requestPasswordReset: async (email: string) => {
        const response = await apiClient.post("/auth/password-reset/", { email });
        return response.data;
    },
    
    resetPassword: async (token: string, new_password: string) => {
        const response = await apiClient.post("/auth/password-reset-confirm/", { 
            token, 
            new_password 
        });
        return response.data;
    },
    
    verifyMFA: async (temp_token: string, mfa_code: string, method: string = "app") => {
        const response = await apiClient.post("/auth/verify-mfa/", { 
            temp_token, 
            mfa_code,
            method
        });
        return response.data;
    },
    
    sendEmailMFA: async (temp_token: string, user_id: string) => {
        const response = await apiClient.post("/auth/mfa/email/send/", {
            temp_token,
            user_id
        });
        return response.data;
    },
    
    enableMFA: async () => {
        const response = await apiClient.post("/auth/mfa/enable/");
        return response.data;
    },
    
    confirmMFA: async (code: string) => {
        const response = await apiClient.post("/auth/mfa/confirm/", { code });
        return response.data;
    },
    
    enableEmailMFA: async () => {
        const response = await apiClient.post("/auth/mfa/email/enable/");
        return response.data;
    },
    
    confirmEmailMFA: async (code: string) => {
        const response = await apiClient.post("/auth/mfa/email/confirm/", { code });
        return response.data;
    },
    
    disableMFA: async (password: string) => {
        const response = await apiClient.post("/auth/mfa/disable/", { password });
        return response.data;
    },
};
