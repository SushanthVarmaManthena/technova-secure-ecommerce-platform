import { settingsService } from "@/services/settingsService";

// get all header settings
export const getHeaderSettings = async () => {
  try {
    return await settingsService.getHeaderSettings();
  } catch (error) {
    console.error("Error fetching header settings:", error);
    return null;
  }
};
