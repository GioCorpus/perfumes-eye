import { api } from "./api";
import type {
  WhatsAppHandoffRequest,
  WhatsAppHandoffResponse,
  WhatsAppLeadList,
  WhatsAppLeadRead,
  WhatsAppLeadFilterParams,
  WhatsAppLeadStatusUpdate,
} from "../types/whatsapp";

export const whatsappApi = {
  async createHandoff(data: WhatsAppHandoffRequest): Promise<WhatsAppHandoffResponse> {
    const response = await api.post<WhatsAppHandoffResponse>("/whatsapp/handoff", data);
    return response.data;
  },

  async listLeads(params: WhatsAppLeadFilterParams): Promise<WhatsAppLeadList> {
    const response = await api.get<WhatsAppLeadList>("/admin/whatsapp/leads", { params });
    return response.data;
  },

  async getLead(leadId: number): Promise<WhatsAppLeadRead> {
    const response = await api.get<WhatsAppLeadRead>(`/admin/whatsapp/leads/${leadId}`);
    return response.data;
  },

  async updateLead(leadId: number, data: WhatsAppLeadStatusUpdate): Promise<WhatsAppLeadRead> {
    const response = await api.patch<WhatsAppLeadRead>(`/admin/whatsapp/leads/${leadId}`, data);
    return response.data;
  },
};