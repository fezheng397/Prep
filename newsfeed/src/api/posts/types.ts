import type { User } from '../User/types';

export interface PostsResponse {
  has_more: boolean;
  next_cursor: string;
  posts: Post[];
}

export interface Post {
  id: number;
  author_id: number;
  content: string;
  created_at: string;
  author: User;
}
