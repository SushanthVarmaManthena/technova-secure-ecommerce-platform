import { createSlice } from "@reduxjs/toolkit";
import { Product } from "@/types/product";

type InitialState = {
  value: Product;
};

const initialState = {
  value: {} as Product,
} as InitialState;

export const productDetails = createSlice({
  name: "productDetails",
  initialState,
  reducers: {
    updateProductDetails: (_, action) => {
      return { value: { ...action.payload } };
    },
  },
});

export const { updateProductDetails } = productDetails.actions;
export default productDetails.reducer;
