export type WhatsAppLeadSource =
  | "product_detail"
  | "cart"
  | "checkout"
  | "order_confirmation"
  | "floating_concierge";

export type WhatsAppLeadStatus =
  | "new"
  | "contacted"
  | "qualified"
  | "converted"
  | "closed";

export interface WhatsAppHandoffRequest {
  source_context: WhatsAppLeadSource;
  variant_id?: number;
  quantity?: number;
  cart_id?: number;
  order_id?: number;
  customer_name?: string;
  customer_phone?: string;
  postal_code?: string;
}

export interface WhatsAppHandoffResponse {
  lead_code: string;
  whatsapp_url: string;
  message_preview: string;
  items_count: number;
}

export interface WhatsAppLeadItem {
  variant_id: number;
  sku: string;
  name: string;
  size_ml?: number;
  is_tester: boolean;
  product_name: string;
  product_slug: string;
  brand_name: string;
  quantity: number;
  unit_price_mxn: number;
  line_total_mxn: number;
  inventory_source: string;
  lead_time_days?: number;
}

export interface WhatsAppLeadRead {
  id: number;
  lead_code: string;
  source_context: WhatsAppLeadSource;
  status: WhatsAppLeadStatus;
  customer_name?: string;
  customer_phone?: string;
  postal_code?: string;
  items_snapshot: { items: WhatsAppLeadItem[] };
  subtotal_mxn: number;
  cart_id?: number;
  order_id?: number;
  generated_message: string;
  admin_notes?: string;
  created_at: string;
  updated_at: string;
}

export interface WhatsAppLeadList {
  items: WhatsAppLeadRead[];
  total: number;
  page: number;
  page_size: number;
}

export interface WhatsAppLeadFilterParams {
  status?: WhatsAppLeadStatus;
  source_context?: WhatsAppLeadSource;
  page: number;
  page_size: number;
}

export interface WhatsAppLeadStatusUpdate {
  status: WhatsAppLeadStatus;
  admin_notes?: string;
}