import { settingsService } from "@/services/settingsService";
import { getHeaderSettings } from "./header-setting";

// get all seo settings
export const getSeoSettings = async () => {
  try {
    return await settingsService.getSeoSettings();
  } catch (error) {
    console.error("Error fetching SEO settings:", error);
    return null;
  }
};

export const getSiteName = async () => {
  try {
    const data = await settingsService.getSeoSettings();
    return data ? data.site_name : process.env.SITE_NAME ? process.env.SITE_NAME : "TechNova";
  } catch (error) {
    console.error("Error fetching site name:", error);
    return "TechNova";
  }
};

// get logo 
export const getLogo = async () => {
  try {
    const headerSettings = await getHeaderSettings();
    return headerSettings ? headerSettings.header_logo : "https://res.cloudinary.com/dc6svbdh9/image/upload/v1746335068/header/tsvfm6pvfwpbpyqdtxwn.svg";
  } catch (error) {
    console.error("Error fetching logo:", error);
    return "https://res.cloudinary.com/dc6svbdh9/image/upload/v1746335068/header/tsvfm6pvfwpbpyqdtxwn.svg";
  }
};

// get email logo
export const getEmailLogo = async () => {
  try {
    const headerSettings = await getHeaderSettings();
    return headerSettings ? headerSettings.email_logo : "https://res.cloudinary.com/dc6svbdh9/image/upload/v1746693785/logo_ouegg7.png";
  } catch (error) {
    console.error("Error fetching email logo:", error);
    return "https://res.cloudinary.com/dc6svbdh9/image/upload/v1746693785/logo_ouegg7.png";
  }
};
